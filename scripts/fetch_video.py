#!/usr/bin/env python3
"""
Universal local content ingestor for InsightCast.
Supports:
  1. Video URLs (YouTube, Bilibili, podcasts, etc.):
     - Fetches metadata via yt-dlp
     - Extracts native/auto subtitles first (fastest & cleanest)
     - Automatically falls back to downloading audio + local faster-whisper transcription
  2. Local audio/video files (.mp3, .m4a, .mp4, .wav, .webm, .mkv):
     - Transcribes locally with faster-whisper
  3. Local books & documents (.epub, .pdf, .txt, .md):
     - Extracts clean structured chapter text

Usage:
  python3 fetch_video.py <url_or_file_path> <output_dir> [--whisper-model base] [--no-whisper]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")

AUDIO_VIDEO_EXTS = {".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac", ".mp4", ".mkv", ".webm", ".mov"}
DOC_EXTS = {".epub", ".pdf", ".txt", ".md"}


def is_url(s: str) -> bool:
    return bool(re.match(r"^https?://", s.strip(), re.I))


def extract_youtube_id(url: str):
    patterns = [
        r"(?:v=|/)([0-9A-Za-z_-]{11})(?:[?&/]|$)",
        r"youtu\.be/([0-9A-Za-z_-]{11})",
        r"shorts/([0-9A-Za-z_-]{11})",
        r"live/([0-9A-Za-z_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return None


def ytdlp_base_cmd():
    cmd = ["yt-dlp", "--no-warnings"]
    if shutil.which("node"):
        cmd += ["--js-runtimes", "node"]
    elif shutil.which("deno"):
        cmd += ["--js-runtimes", "deno"]
    return cmd


def fetch_yt_dlp_info(url: str):
    cmd = ytdlp_base_cmd() + ["--dump-single-json", "--skip-download", url]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if res.returncode != 0:
        return None, res.stderr.strip()
    try:
        return json.loads(res.stdout), None
    except Exception as e:
        return None, str(e)


def try_youtube_transcript_api(video_id: str):
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        ytt = YouTubeTranscriptApi()
        transcript_list = ytt.list(video_id)
        preferred = ["zh-Hans", "zh-CN", "zh", "zh-Hant", "zh-TW", "en", "en-US"]
        chosen = None
        for lang in preferred:
            try:
                chosen = transcript_list.find_manually_created_transcript([lang])
                break
            except Exception:
                pass
        if chosen is None:
            for lang in preferred:
                try:
                    chosen = transcript_list.find_generated_transcript([lang])
                    break
                except Exception:
                    pass
        if chosen is None:
            for t in transcript_list:
                chosen = t
                break
        if chosen is None:
            return None, "No transcripts listed"
        fetched = chosen.fetch()
        segments = []
        for item in fetched:
            text = item.text if hasattr(item, "text") else item["text"]
            start = item.start if hasattr(item, "start") else item["start"]
            dur = item.duration if hasattr(item, "duration") else item.get("duration", 0)
            segments.append({
                "start": round(float(start), 2),
                "duration": round(float(dur), 2),
                "text": text.replace("\n", " ").strip(),
            })
        return {
            "source": "youtube_transcript_api",
            "language": getattr(chosen, "language_code", "unknown"),
            "segments": segments,
        }, None
    except Exception as e:
        return None, str(e)


def try_yt_dlp_subtitles(url: str, out_dir: Path):
    sub_dir = out_dir / "subs_tmp"
    sub_dir.mkdir(parents=True, exist_ok=True)
    cmd = ytdlp_base_cmd() + [
        "--skip-download",
        "--write-subs",
        "--write-auto-subs",
        "--sub-langs", "zh-Hans,zh-CN,zh,zh-Hant,en.*",
        "--sub-format", "json3/vtt/srt",
        "-o", str(sub_dir / "sub.%(ext)s"),
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    files = [f for f in sub_dir.glob("*") if "live_chat" not in f.name]
    if not files:
        return None, res.stderr.strip() or "No subtitle files downloaded"
    files.sort(key=lambda f: (0 if f.suffix == ".json3" else 1 if f.suffix == ".vtt" else 2, f.name))
    chosen = files[0]
    segments = []
    if chosen.suffix == ".json3":
        data = json.loads(chosen.read_text(encoding="utf-8"))
        for ev in data.get("events", []):
            segs = ev.get("segs")
            if not segs:
                continue
            txt = "".join(s.get("utf8", "") for s in segs).replace("\n", " ").strip()
            if not txt:
                continue
            segments.append({
                "start": round(ev.get("tStartMs", 0) / 1000.0, 2),
                "duration": round(ev.get("dDurationMs", 0) / 1000.0, 2),
                "text": txt,
            })
    else:
        raw = chosen.read_text(encoding="utf-8", errors="ignore")
        blocks = re.split(r"\n\s*\n", raw)
        ts_re = re.compile(r"(\d+:)?(\d+):(\d+)[\.,](\d+)\s*-->\s*(\d+:)?(\d+):(\d+)[\.,](\d+)")
        last_text = ""
        for b in blocks:
            lines = [l.strip() for l in b.splitlines() if l.strip()]
            m = None
            text_lines = []
            for l in lines:
                if not m:
                    m = ts_re.search(l)
                else:
                    clean = re.sub(r"<[^>]+>", "", l).strip()
                    if clean:
                        text_lines.append(clean)
            if m and text_lines:
                h = int(m.group(1)[:-1]) if m.group(1) else 0
                mi = int(m.group(2))
                s = int(m.group(3))
                ms = int(m.group(4).ljust(3, "0")[:3])
                start = h * 3600 + mi * 60 + s + ms / 1000.0
                txt = " ".join(text_lines)
                if txt != last_text:
                    segments.append({"start": round(start, 2), "duration": 0, "text": txt})
                    last_text = txt
    return {"source": f"yt-dlp:{chosen.name}", "language": chosen.name, "segments": segments}, None


def download_audio(url: str, out_dir: Path):
    audio_tpl = str(out_dir / "source_audio.%(ext)s")
    cmd = ytdlp_base_cmd() + [
        "-f", "bestaudio[abr<=96]/bestaudio/best",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", "64K",
        "-o", audio_tpl,
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if res.returncode != 0:
        return None, res.stderr.strip()
    mp3s = list(out_dir.glob("source_audio.*"))
    if not mp3s:
        return None, "Audio download succeeded but output file not found"
    return mp3s[0], None


def transcribe_with_whisper(audio_path: Path, model_size: str = "base"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None, "faster-whisper not installed (pip install faster-whisper)"

    # Auto-select device
    device = "cpu"
    compute_type = "int8"
    try:
        import torch
        if torch.cuda.is_available():
            device = "cuda"
            compute_type = "float16"
    except Exception:
        pass

    print(f"Transcribing {audio_path.name} locally with faster-whisper ({model_size}, {device}/{compute_type})...")
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segs_iter, info = model.transcribe(str(audio_path), vad_filter=True, beam_size=3)
    segments = []
    for seg in segs_iter:
        txt = seg.text.strip()
        if txt:
            segments.append({
                "start": round(float(seg.start), 2),
                "duration": round(float(seg.end - seg.start), 2),
                "text": txt,
            })
    return {
        "source": f"faster-whisper:{model_size}",
        "language": getattr(info, "language", "unknown"),
        "segments": segments,
    }, None


def extract_document(file_path: Path):
    ext = file_path.suffix.lower()
    chapters = []
    if ext in {".txt", ".md"}:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        chapters.append({"title": file_path.stem, "text": text})
    elif ext == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(file_path))
        pages = []
        for idx, page in enumerate(reader.pages, start=1):
            t = (page.extract_text() or "").strip()
            if t:
                pages.append(f"[P.{idx}] {t}")
        chapters.append({"title": file_path.stem, "text": "\n\n".join(pages)})
    elif ext == ".epub":
        import ebooklib
        from ebooklib import epub
        from bs4 import BeautifulSoup
        book = epub.read_epub(str(file_path))
        for idx, item in enumerate(book.get_items_of_type(ebooklib.ITEM_DOCUMENT), start=1):
            soup = BeautifulSoup(item.get_content(), "html.parser")
            heading = soup.find(["h1", "h2", "h3"])
            title = heading.get_text(" ", strip=True) if heading else f"章节 {idx}"
            text = soup.get_text("\n", strip=True)
            if len(text) > 80:
                chapters.append({"title": title, "text": text})
    return chapters


def write_readable_transcript(segments: list, out_file: Path):
    lines = []
    for s in segments:
        sec = int(s["start"])
        ts = f"{sec // 3600:02d}:{(sec % 3600) // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60:02d}:{sec % 60:02d}"
        lines.append(f"[{ts}] {s['text']}")
    out_file.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Universal content fetcher & local transcriber")
    parser.add_argument("source", help="Video/podcast URL or local audio/video/book file path")
    parser.add_argument("output_dir", help="Output working directory")
    parser.add_argument("--whisper-model", default="base", help="faster-whisper model size: tiny/base/small/medium")
    parser.add_argument("--no-whisper", action="store_true", help="Skip local Whisper fallback if subtitles missing")
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    result = {"source": args.source, "kind": None, "meta": None, "transcript": None, "chapters": None, "errors": []}

    if is_url(args.source):
        result["kind"] = "url"
        info, err = fetch_yt_dlp_info(args.source)
        if info:
            result["meta"] = {
                "id": info.get("id"),
                "title": info.get("title"),
                "uploader": info.get("uploader") or info.get("channel"),
                "duration": info.get("duration"),
                "upload_date": info.get("upload_date"),
                "description": (info.get("description") or "")[:2000],
                "thumbnail": info.get("thumbnail"),
                "webpage_url": info.get("webpage_url") or args.source,
            }
        else:
            result["errors"].append(f"yt-dlp info: {err}")

        vid = extract_youtube_id(args.source)
        if vid:
            tr, err = try_youtube_transcript_api(vid)
            if tr and tr.get("segments"):
                result["transcript"] = tr
            else:
                result["errors"].append(f"youtube_transcript_api: {err}")

        if not result["transcript"]:
            tr, err = try_yt_dlp_subtitles(args.source, out_dir)
            if tr and tr.get("segments"):
                result["transcript"] = tr
            else:
                result["errors"].append(f"yt-dlp subs: {err}")

        if not result["transcript"] and not args.no_whisper:
            print("No subtitles available; falling back to local audio download + faster-whisper...")
            audio_path, err = download_audio(args.source, out_dir)
            if audio_path:
                tr, werr = transcribe_with_whisper(audio_path, args.whisper_model)
                if tr and tr.get("segments"):
                    result["transcript"] = tr
                else:
                    result["errors"].append(f"whisper: {werr}")
            else:
                result["errors"].append(f"audio download: {err}")

    else:
        fp = Path(args.source).expanduser().resolve()
        if not fp.exists():
            print(f"File not found: {fp}", file=sys.stderr)
            sys.exit(1)
        ext = fp.suffix.lower()
        result["meta"] = {"title": fp.stem, "filename": fp.name}
        if ext in AUDIO_VIDEO_EXTS:
            result["kind"] = "local_media"
            tr, err = transcribe_with_whisper(fp, args.whisper_model)
            if tr:
                result["transcript"] = tr
            else:
                result["errors"].append(f"whisper: {err}")
        elif ext in DOC_EXTS:
            result["kind"] = "book_or_doc"
            chapters = extract_document(fp)
            result["chapters"] = chapters
            (out_dir / "book_text.txt").write_text(
                "\n\n".join(f"# {c['title']}\n\n{c['text']}" for c in chapters), encoding="utf-8"
            )
            print(f"Extracted {len(chapters)} chapters -> {out_dir / 'book_text.txt'}")
        else:
            print(f"Unsupported file extension: {ext}", file=sys.stderr)
            sys.exit(1)

    if result["transcript"] and result["transcript"].get("segments"):
        write_readable_transcript(result["transcript"]["segments"], out_dir / "transcript.txt")
        print(f"Transcript ready: {out_dir / 'transcript.txt'} ({len(result['transcript']['segments'])} segments)")

    (out_dir / "fetched.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved metadata & results to {out_dir / 'fetched.json'}")
    if result["errors"] and not result["transcript"] and not result["chapters"]:
        print("Errors:", result["errors"], file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
