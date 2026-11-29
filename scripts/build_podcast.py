#!/usr/bin/env python3
"""
Synthesize a dual-host Chinese (male + female) podcast with millisecond-accurate
synchronized subtitles (JSON, SRT, LRC) using MiniMax Speech-2.8-HD (preferred when
MINIMAX_API_KEY is configured in .env) or Edge Neural TTS fallback, mastered via ffmpeg.

Input JSON format:
[
  {"speaker": "F", "name": "小桑", "text": "..."},
  {"speaker": "M", "name": "布拿拿", "text": "..."}
]

Usage:
  python3 build_podcast.py <script.json> <output_dir> [--engine auto|minimax|edge] [--preset ...]
"""
import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")

import requests

ROOT = Path(__file__).resolve().parent.parent

MINIMAX_PRESETS = {
    "mm_bestie": {
        "F": {"voice_id": "Chinese (Mandarin)_Warm_Bestie", "speed": 1.04, "pitch": 0},
        "M": {"voice_id": "Chinese (Mandarin)_Gentleman", "speed": 1.03, "pitch": 0},
    },
    "mm_radio": {
        "F": {"voice_id": "Chinese (Mandarin)_Gentle_Senior", "speed": 1.02, "pitch": 0},
        "M": {
            "voice_id": "insightcast-shufeng-v2-clean",
            "speed": 0.99,
            "pitch": 0,
            "af": "afftdn=nf=-28:tn=1,equalizer=f=3400:width_type=q:width=1.4:g=1.5",
        },
    },
    "mm_exec": {
        "F": {"voice_id": "Chinese (Mandarin)_Wise_Women", "speed": 1.03, "pitch": 0},
        "M": {"voice_id": "Chinese (Mandarin)_Reliable_Executive", "speed": 1.02, "pitch": 0},
    },
    "mm_youth": {
        "F": {"voice_id": "Chinese (Mandarin)_Crisp_Girl", "speed": 1.04, "pitch": 0},
        "M": {"voice_id": "Chinese (Mandarin)_Sincere_Adult", "speed": 1.03, "pitch": 0},
    },
}

EDGE_PRESETS = {
    "tw_warm": {
        "F": {"voice": "zh-TW-HsiaoChenNeural", "rate": "+0%", "pitch": "+0Hz"},
        "M": {"voice": "zh-CN-YunyangNeural", "rate": "+0%", "pitch": "-1Hz"},
    },
    "copilot_hd": {
        "F": {"voice": "en-US-AvaMultilingualNeural", "rate": "+0%", "pitch": "+0Hz"},
        "M": {"voice": "en-US-BrianMultilingualNeural", "rate": "+0%", "pitch": "+0Hz"},
    },
    "radio_pro": {
        "F": {"voice": "zh-TW-HsiaoYuNeural", "rate": "+0%", "pitch": "+0Hz"},
        "M": {"voice": "zh-CN-YunjianNeural", "rate": "-2%", "pitch": "-2Hz"},
    },
    "mandarin_deep": {
        "F": {"voice": "zh-CN-XiaoyiNeural", "rate": "-2%", "pitch": "-1Hz"},
        "M": {"voice": "zh-CN-YunyangNeural", "rate": "+0%", "pitch": "-1Hz"},
    },
}

DEFAULT_NAMES = {
    "F": "小桑",
    "M": "布拿拿",
}

SAMPLE_RATE = "44100"


def load_dotenv():
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        os.environ.setdefault(k, v)


def fmt_srt_time(ms: int) -> str:
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def fmt_lrc_time(ms: int) -> str:
    m = ms // 60000
    s = (ms % 60000) // 1000
    cs = (ms % 1000) // 10
    return f"{m:02d}:{s:02d}.{cs:02d}"


def get_duration_ms(audio_path: Path) -> int:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return int(round(float(out) * 1000))


def generate_silence(duration_ms: int, out_path: Path):
    sec = duration_ms / 1000.0
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "lavfi",
            "-i", f"anullsrc=r={SAMPLE_RATE}:cl=mono",
            "-t", f"{sec:.3f}",
            "-c:a", "pcm_s16le",
            str(out_path),
        ],
        check=True,
        capture_output=True,
    )


def trim_and_to_wav(mp3_path: Path, wav_path: Path, extra_af: str = ""):
    """Gently trim dead silence while keeping natural breath tails + micro-fades to eliminate splice pops."""
    af = (
        "highpass=f=80,"
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-54dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_silence=0.09:start_threshold=-54dB,"
        "afade=t=in:d=0.018,"
        "areverse,"
        "afade=t=in:d=0.012"
    )
    if extra_af:
        af = f"{af},{extra_af}"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(mp3_path),
            "-af", af,
            "-ar", SAMPLE_RATE, "-ac", "1", "-c:a", "pcm_s16le",
            str(wav_path),
        ],
        check=True,
        capture_output=True,
    )


def synth_line_minimax(idx: int, total: int, item: dict, tmp_dir: Path, voice_cfg: dict, api_key: str, base_url: str, model: str) -> Path:
    speaker = item.get("speaker", "F").upper()
    cfg = voice_cfg.get(speaker, voice_cfg["F"])
    text = item["text"].strip()
    raw_audio = tmp_dir / f"line_{idx:04d}.flac"

    # Resume support: reuse already-generated line if non-empty
    if raw_audio.exists() and raw_audio.stat().st_size > 400:
        return raw_audio

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "text": text,
        "stream": False,
        "voice_setting": {
            "voice_id": cfg["voice_id"],
            "speed": cfg.get("speed", 1.03),
            "vol": 1.0,
            "pitch": cfg.get("pitch", 0),
        },
        "audio_setting": {
            "sample_rate": 44100,
            "format": "flac",
            "channel": 1,
        },
    }

    url = f"{base_url.rstrip('/')}/v1/t2a_v2"
    last_err = None
    for attempt in range(8):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=45)
            data = resp.json()
            br = data.get("base_resp", {})
            sc = br.get("status_code", -1)
            audio_hex = (data.get("data") or {}).get("audio")
            if resp.status_code == 200 and sc == 0 and audio_hex:
                raw_audio.write_bytes(bytes.fromhex(audio_hex))
                if raw_audio.stat().st_size > 400:
                    if (idx + 1) % 10 == 0 or idx + 1 == total:
                        print(f"  MiniMax progress: {idx + 1}/{total}", flush=True)
                    return raw_audio
            last_err = f"HTTP {resp.status_code} status={sc} msg={br.get('status_msg')}"
            if sc == 1008:
                raise RuntimeError(f"MiniMax TTS failed on line {idx}: {last_err}")
            if sc == 1002 or resp.status_code == 429:
                wait_s = min(25, 8 + attempt * 4)
                print(f"  [RPM limit on line {idx + 1}/{total}] waiting {wait_s}s...", flush=True)
                time.sleep(wait_s)
                continue
        except Exception as e:
            last_err = str(e)
        time.sleep(2.0 * (attempt + 1))

    raise RuntimeError(f"MiniMax TTS failed on line {idx}: {last_err}")


def synthesize_all_minimax(script: list, tmp_dir: Path, voice_cfg: dict, api_key: str, base_url: str, model: str):
    results = []
    total = len(script)
    min_interval = 3.2  # ~18 RPM safe pacing for standard MiniMax accounts
    for i, item in enumerate(script):
        t0 = time.monotonic()
        path = synth_line_minimax(i, total, item, tmp_dir, voice_cfg, api_key, base_url, model)
        results.append(path)
        elapsed = time.monotonic() - t0
        if i < total - 1 and elapsed < min_interval:
            time.sleep(min_interval - elapsed)
    return results


async def synth_line_edge(idx: int, item: dict, tmp_dir: Path, sem: asyncio.Semaphore, voice_cfg: dict):
    import edge_tts

    speaker = item.get("speaker", "F").upper()
    cfg = voice_cfg.get(speaker, voice_cfg["F"])
    text = item["text"].strip()
    raw_mp3 = tmp_dir / f"line_{idx:04d}.mp3"

    async with sem:
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(
                    text,
                    voice=cfg["voice"],
                    rate=cfg.get("rate", "+0%"),
                    pitch=cfg.get("pitch", "+0Hz"),
                )
                await comm.save(str(raw_mp3))
                if raw_mp3.exists() and raw_mp3.stat().st_size > 200:
                    return raw_mp3
            except Exception as e:
                if attempt == 2:
                    raise RuntimeError(f"Edge TTS failed on line {idx}: {e}") from e
                await asyncio.sleep(1.5 * (attempt + 1))
    return raw_mp3


async def synthesize_all_edge(script: list, tmp_dir: Path, voice_cfg: dict):
    sem = asyncio.Semaphore(4)
    tasks = [synth_line_edge(i, item, tmp_dir, sem, voice_cfg) for i, item in enumerate(script)]
    return await asyncio.gather(*tasks)


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Build synced dual-host podcast MP3 + subtitles")
    parser.add_argument("script_json", help="Path to dialogue script JSON")
    parser.add_argument("output_dir", help="Episode output directory")
    parser.add_argument("--engine", default="auto", choices=["auto", "minimax", "edge"], help="TTS engine")
    parser.add_argument("--preset", default=None, help="Voice preset name")
    parser.add_argument("--voice-f", help="Override female voice ID")
    parser.add_argument("--voice-m", help="Override male voice ID")
    parser.add_argument("--model", default=os.environ.get("MINIMAX_MODEL", "speech-2.8-hd"), help="MiniMax TTS model")
    parser.add_argument("--out-name", default="podcast.mp3", help="Output MP3 filename")
    args = parser.parse_args()

    api_key = os.environ.get("MINIMAX_API_KEY", "").strip()
    base_url = os.environ.get("MINIMAX_BASE_URL", "https://api.minimaxi.com").strip()

    engine = args.engine
    if engine == "auto":
        if args.preset in EDGE_PRESETS:
            engine = "edge"
        elif api_key:
            engine = "minimax"
        else:
            engine = "edge"

    script_path = Path(args.script_json)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    script = json.loads(script_path.read_text(encoding="utf-8"))

    if engine == "minimax":
        if not api_key:
            raise RuntimeError("MINIMAX_API_KEY not found in .env or environment.")
        preset = args.preset or "mm_bestie"
        if preset not in MINIMAX_PRESETS:
            raise ValueError(f"Unknown MiniMax preset '{preset}'. Choices: {list(MINIMAX_PRESETS.keys())}")
        tmp_dir = out_dir / f"_tts_tmp_{preset}"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        voice_cfg = {
            "F": dict(MINIMAX_PRESETS[preset]["F"]),
            "M": dict(MINIMAX_PRESETS[preset]["M"]),
        }
        if args.voice_f:
            voice_cfg["F"]["voice_id"] = args.voice_f
        if args.voice_m:
            voice_cfg["M"]["voice_id"] = args.voice_m

        print(f"Synthesizing {len(script)} turns via MiniMax {args.model} (preset={preset}: F={voice_cfg['F']['voice_id']}, M={voice_cfg['M']['voice_id']})...", flush=True)
        raw_mp3s = synthesize_all_minimax(script, tmp_dir, voice_cfg, api_key, base_url, args.model)
        meta_voices = {"F": voice_cfg["F"]["voice_id"], "M": voice_cfg["M"]["voice_id"]}
        master_af = (
            "highpass=f=65,"
            "equalizer=f=150:t=q:w=1.1:g=0.8,"
            "loudnorm=I=-16:TP=-1.5:LRA=11"
        )
    else:
        preset = args.preset or "tw_warm"
        if preset not in EDGE_PRESETS:
            raise ValueError(f"Unknown Edge preset '{preset}'. Choices: {list(EDGE_PRESETS.keys())}")
        tmp_dir = out_dir / f"_tts_tmp_{preset}"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        voice_cfg = {
            "F": dict(EDGE_PRESETS[preset]["F"]),
            "M": dict(EDGE_PRESETS[preset]["M"]),
        }
        if args.voice_f:
            voice_cfg["F"]["voice"] = args.voice_f
        if args.voice_m:
            voice_cfg["M"]["voice"] = args.voice_m

        print(f"Synthesizing {len(script)} turns via Edge TTS (preset={preset}: F={voice_cfg['F']['voice']}, M={voice_cfg['M']['voice']})...", flush=True)
        raw_mp3s = asyncio.run(synthesize_all_edge(script, tmp_dir, voice_cfg))
        meta_voices = {"F": voice_cfg["F"]["voice"], "M": voice_cfg["M"]["voice"]}
        master_af = (
            "highpass=f=65,"
            "equalizer=f=170:t=q:w=1.1:g=2.2,"
            "equalizer=f=3200:t=q:w=1.4:g=-2.4,"
            "equalizer=f=9500:t=q:w=1.2:g=1.2,"
            "dynaudnorm=f=180:g=17:p=0.92"
        )

    pause_turn = tmp_dir / "pause_turn.wav"
    pause_section = tmp_dir / "pause_section.wav"
    pause_intro = tmp_dir / "pause_intro.wav"
    generate_silence(260, pause_turn)
    generate_silence(620, pause_section)
    generate_silence(380, pause_intro)

    concat_list = []
    timeline = []
    cursor_ms = 0

    concat_list.append(pause_intro)
    cursor_ms += get_duration_ms(pause_intro)

    for i, (item, raw_mp3) in enumerate(zip(script, raw_mp3s)):
        speaker = item.get("speaker", "F").upper()
        extra_af = voice_cfg.get(speaker, {}).get("af", "")
        wav_path = tmp_dir / f"line_{i:04d}.wav"
        trim_and_to_wav(raw_mp3, wav_path, extra_af=extra_af)
        dur_ms = get_duration_ms(wav_path)
        if dur_ms < 100:
            fb_cmd = ["ffmpeg", "-y", "-i", str(raw_mp3)]
            if extra_af:
                fb_cmd += ["-af", extra_af]
            fb_cmd += ["-ar", SAMPLE_RATE, "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)]
            subprocess.run(fb_cmd, check=True, capture_output=True)
            dur_ms = get_duration_ms(wav_path)

        start_ms = cursor_ms
        end_ms = cursor_ms + dur_ms
        timeline.append({
            "index": i,
            "speaker": speaker,
            "name": item.get("name") or DEFAULT_NAMES.get(speaker, "主播"),
            "text": item["text"].strip(),
            "start_ms": start_ms,
            "end_ms": end_ms,
            "section": item.get("section"),
        })
        concat_list.append(wav_path)
        cursor_ms = end_ms

        if i < len(script) - 1:
            next_section = script[i + 1].get("section")
            p_file = pause_section if next_section else pause_turn
            concat_list.append(p_file)
            cursor_ms += get_duration_ms(p_file)

    concat_list.append(pause_intro)
    cursor_ms += get_duration_ms(pause_intro)

    list_file = tmp_dir / "concat.txt"
    list_file.write_text("\n".join(f"file '{p.resolve()}'" for p in concat_list), encoding="utf-8")

    out_mp3 = out_dir / args.out_name
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(list_file),
            "-af", master_af,
            "-c:a", "libmp3lame", "-b:a", "128k", "-ar", SAMPLE_RATE, "-ac", "1",
            str(out_mp3),
        ],
        check=True,
        capture_output=True,
    )

    actual_total_ms = get_duration_ms(out_mp3)

    ts_payload = {
        "duration_ms": actual_total_ms,
        "duration_sec": round(actual_total_ms / 1000.0, 2),
        "engine": engine,
        "model": args.model if engine == "minimax" else "edge-tts",
        "preset": preset,
        "voices": meta_voices,
        "lines": timeline,
    }

    if args.out_name == "podcast.mp3":
        (out_dir / "timestamps.json").write_text(
            json.dumps(ts_payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        srt_lines = []
        for idx, t in enumerate(timeline, start=1):
            srt_lines.append(f"{idx}")
            srt_lines.append(f"{fmt_srt_time(t['start_ms'])} --> {fmt_srt_time(t['end_ms'])}")
            srt_lines.append(f"[{t['name']}] {t['text']}")
            srt_lines.append("")
        (out_dir / "podcast.srt").write_text("\n".join(srt_lines), encoding="utf-8")

        lrc_lines = []
        for t in timeline:
            lrc_lines.append(f"[{fmt_lrc_time(t['start_ms'])}]{t['name']}：{t['text']}")
        (out_dir / "podcast.lrc").write_text("\n".join(lrc_lines), encoding="utf-8")
    else:
        stem = Path(args.out_name).stem
        (out_dir / f"{stem}_timestamps.json").write_text(
            json.dumps(ts_payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print(f"Podcast built: {out_mp3} ({actual_total_ms/1000:.1f}s, {len(timeline)} synced lines)", flush=True)


if __name__ == "__main__":
    main()
