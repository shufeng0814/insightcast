#!/usr/bin/env python3
"""
Assemble EP00 episode.json and data/episodes.json from timestamps.json.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EP_DIR = ROOT / "episodes" / "ep00-insightcast-guide"
ts = json.loads((EP_DIR / "timestamps.json").read_text(encoding="utf-8"))

dur_sec = int(round(ts["duration_sec"]))
dur_str = f"{dur_sec // 60:02d}:{dur_sec % 60:02d}"

diagram_svg = """<svg viewBox="0 0 760 220" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="眼耳分离知识消化流程图">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="currentColor" opacity="0.55"/>
    </marker>
  </defs>
  <g font-family="'Noto Sans SC', 'PingFang SC', sans-serif" fill="currentColor">
    <!-- Input -->
    <rect x="14" y="66" width="136" height="88" rx="14" fill="var(--surface)" stroke="var(--border-strong)" stroke-width="1.3"/>
    <text x="82" y="98" text-anchor="middle" font-size="13" font-weight="700">任意输入源</text>
    <text x="82" y="120" text-anchor="middle" font-size="11.5" opacity="0.72">视频链接 / 音视频</text>
    <text x="82" y="138" text-anchor="middle" font-size="11.5" opacity="0.72">电子书 / 长文 PDF</text>

    <line x1="150" y1="110" x2="188" y2="110" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.5" marker-end="url(#arrow)"/>

    <!-- Diagnostic -->
    <rect x="194" y="60" width="152" height="100" rx="14" fill="var(--surface-subtle)" stroke="var(--accent)" stroke-width="1.4"/>
    <text x="270" y="92" text-anchor="middle" font-size="12" font-weight="700" fill="var(--accent)">智能体检 &amp; 路由</text>
    <text x="270" y="114" text-anchor="middle" font-size="11.5" opacity="0.82">评估：时长 × 信息密度</text>
    <text x="270" y="134" text-anchor="middle" font-size="11.5" opacity="0.72">动态决定篇幅，拒绝注水</text>

    <!-- Branch to Eyes -->
    <path d="M 346 92 C 378 92, 378 54, 412 54" fill="none" stroke="var(--sage)" stroke-width="1.6" marker-end="url(#arrow)"/>
    <!-- Branch to Ears -->
    <path d="M 346 128 C 378 128, 378 166, 412 166" fill="none" stroke="var(--accent)" stroke-width="1.6" marker-end="url(#arrow)"/>

    <!-- Eyes Output -->
    <rect x="418" y="16" width="326" height="78" rx="14" fill="var(--surface)" stroke="var(--sage)" stroke-width="1.3"/>
    <text x="436" y="42" font-size="12" font-weight="700" fill="var(--sage)">给眼睛看 · 结构化图文笔记</text>
    <text x="436" y="63" font-size="12" opacity="0.86">① 核心要点与结论 + 逻辑图解</text>
    <text x="436" y="81" font-size="12" opacity="0.75">② 独立区块「底层思考逻辑拆解」（按需展开）</text>

    <!-- Ears Output -->
    <rect x="418" y="124" width="326" height="78" rx="14" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.3"/>
    <text x="436" y="150" font-size="12" font-weight="700" fill="var(--accent)">给耳朵听 · 双人男女同步播客</text>
    <text x="436" y="171" font-size="12" opacity="0.86">默认纯内容本位对谈，去 AI 味、好懂好听</text>
    <text x="436" y="189" font-size="12" opacity="0.75">毫秒级滚动字幕 · 点击跳转 · 一键链接分享</text>
  </g>
</svg>"""

episode = {
    "slug": "ep00-insightcast-guide",
    "issue_no": "EP.00 创刊示范",
    "type": "guide",
    "type_label": "示范导览",
    "date": "2026-11-27",
    "author": "听见逻辑 · InsightCast",
    "title": "「眼耳分离」知识消化法：把长视频与厚书变成专属双人播客",
    "takeaway": "这是你的专属知识播客站示范期：你可以直接试听男女双人播客、体验点击字幕跳转播放，并预览「图文逻辑拆解 + 纯内容播客」的眼耳分离设计。",
    "cover": "./episodes/ep00-insightcast-guide/cover.jpg",
    "audio_url": "./episodes/ep00-insightcast-guide/podcast.mp3",
    "srt_url": "./episodes/ep00-insightcast-guide/podcast.srt",
    "lrc_url": "./episodes/ep00-insightcast-guide/podcast.lrc",
    "podcast_duration": dur_str,
    "podcast_mode": "内容本位 · 轻松对谈",
    "density": "高密度示范",
    "source_url": "",
    "transcript_tab_label": "工作流说明稿",
    "diagnostic": {
        "source_length": "全套工作流设计",
        "density": "高 · 核心架构提炼",
        "podcast_strategy": f"男女双人试听 · {dur_str}",
    },
    "summary": {
        "core_conclusion": "高效率的知识吸收不是把视频强行压成干巴巴的提纲，而是做到「眼耳分离 + 动态定档」：耳朵听生动流畅的纯内容双人播客，眼睛看结构清晰的结论与底层逻辑拆解。",
        "takeaways": [
            {
                "title": "眼耳分离：播客讲透内容，图文拆透逻辑",
                "detail": "通勤或做事时听播客，默认聚焦知识、故事和事件本身，不跳戏硬分析 UP 主；需要复盘深究时，打开图文页独立区块即可细看作者的底层思考路径。",
            },
            {
                "title": "智能体检与动态定档：拒绝注水，也拒绝强行拔高",
                "detail": "按「原始时长 × 信息密度」自动路由：长而水的直播强力脱水成 5～8 分钟精华；短而硬的科普反向展开补全前提；大部头电子书支持单集精讲或分集连载。",
            },
            {
                "title": "毫秒级同步字幕 + 一键分享给朋友",
                "detail": "每期播客自带精准对齐的滚动逐字字幕，点哪句跳哪句；同时保留独立 MP3 / SRT / LRC 文件，每期拥有专属直达链接，发给朋友手机点开就能听。",
            },
        ],
        "diagram_svg": diagram_svg,
        "diagram_caption": "图 1｜InsightCast「智能体检 → 眼耳分离双轨产出」架构图",
    },
    "logic": {
        "heading": "底层思考逻辑拆解：为什么这样设计工作流？",
        "steps": [
            {
                "tag": "01 · 问题起点",
                "title": "解决「收藏等于看过」与「AI 总结两头不讨好」",
                "detail": "多数长视频节奏拖沓、信息稀疏，直接看耗时太长；而传统 AI 总结要么沦为干瘪的提纲，要么在播客里强行分析作者思维导致听感割裂。",
            },
            {
                "tag": "02 · 隐含前提",
                "title": "听觉通道与视觉通道的认知负载完全不同",
                "detail": "听觉是线性通道，擅长吸收故事感、对话感和类比；视觉是空间通道，擅长扫读层级结构、因果链条和可复用的方法论框架。",
            },
            {
                "tag": "03 · 推演路径",
                "title": "先按信息密度定档，再把两种诉求解耦到不同界面",
                "detail": "在转录与生成之间插入体检层，决定压缩还是展开；随后把「听爽内容」交给双人播客，把「拆解思维模型」做成图文页可折叠的独立模块。",
            },
            {
                "tag": "04 · 适用边界",
                "title": "受限网站需由本地音视频或电子书文件兜底",
                "detail": "公开可抓取的视频与电子书可全自动直通；遇到需登录、强反爬或屏蔽云端 IP 的链接时，只需上传音视频或字幕文件即可无缝接管后续全流程。",
            },
        ],
        "formula": "高效知识消化 = 信息密度体检（去水/展开） × 听觉内容沉浸（双人播客） × 视觉逻辑沉淀（独立拆解区）",
    },
    "synced_lines": ts["lines"],
    "original_transcript": [
        "【使用指南】这是「听见逻辑 · InsightCast」自动生成的创刊示范期（EP.00），用来验证你的专属站点排版、双人中文神经语音合成（女声小桑 + 男声布拿拿）、毫秒级同步字幕滚动与跳转、倍速播放以及手机端分享体验。",
        "以后每当你发来一个新的视频链接、音视频文件、字幕文本或电子书（EPUB / PDF / TXT），工作流会自动完成以下步骤：",
        "1. 内容获取与逐字转录：优先提取原生字幕，无字幕或上传音频时转写为清晰分段的原文稿；电子书则解析完整目录与章节原文。",
        "2. 智能体检与动态路由：评估原始内容体量、有效信息密度与题材类型，自动匹配最合适的图文深度与播客时长（不注水，也不对浅内容强行拔高）。",
        "3. 图文深度总结（给眼睛看）：输出「模块一：核心要点与结论 + 可视化结构图」与「模块二：底层思考逻辑拆解（独立折叠区块）」，并配以风格统一的编辑部插画封面。",
        "4. 双人男女播客（给耳朵听）：改写为自然去 AI 味的中文双人对话脚本，合成男女声 MP3 音频，并同步输出毫秒级对齐的网页交互字幕、SRT 与 LRC 字幕文件。",
        "5. 一键更新到个人站点：自动写入 data/episodes.json 并生成专属分享链接（?ep=期数标识），无论是自己添加到手机主屏幕当私人播客 App，还是转发链接给朋友试听阅读，都能直接打开。",
    ],
}

(EP_DIR / "episode.json").write_text(json.dumps(episode, ensure_ascii=False, indent=2), encoding="utf-8")

index_data = {
    "site": {
        "name": "听见逻辑 · InsightCast",
        "tagline": "听懂内容 看透底层逻辑",
    },
    "episodes": [
        {
            "slug": episode["slug"],
            "issue_no": episode["issue_no"],
            "type": episode["type"],
            "type_label": episode["type_label"],
            "date": episode["date"],
            "author": episode["author"],
            "title": episode["title"],
            "takeaway": episode["takeaway"],
            "cover": episode["cover"],
            "podcast_duration": episode["podcast_duration"],
            "podcast_mode": episode["podcast_mode"],
            "density": episode["density"],
        }
    ],
}

(ROOT / "data").mkdir(parents=True, exist_ok=True)
(ROOT / "data" / "episodes.json").write_text(json.dumps(index_data, ensure_ascii=False, indent=2), encoding="utf-8")
print("Assembled episode.json and data/episodes.json successfully!")
