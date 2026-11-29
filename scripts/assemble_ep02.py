#!/usr/bin/env python3
"""
Assemble episodes/ep02-wealth-freedom-overview/episode.json from timestamps.json
and extracted chapters of 《孙宇晨：财富自由革命之路》(001-145).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EP_DIR = ROOT / "episodes" / "ep02-wealth-freedom-overview"
CH_DIR = ROOT / "work" / "wealth-freedom-series" / "chapters"


def load_polished_excerpt(cid: str, max_chars: int = 1100) -> str:
    p = CH_DIR / f"{cid}.txt"
    if not p.exists():
        return ""
    raw = p.read_text(encoding="utf-8")
    # Prefer Polished Transcript section if present
    if "## Polished Transcript" in raw:
        body = raw.split("## Polished Transcript", 1)[1].strip()
    elif "## Raw Transcript" in raw:
        body = raw.split("## Raw Transcript", 1)[1].strip()
        body = re.sub(r"\[\d{2}:\d{2}(?::\d{2})?\]\s*", "", body)
    else:
        body = raw
    # Strip boilerplate intro lines
    body = re.sub(r"\s+", " ", body).strip()
    title_line = raw.splitlines()[0].strip()
    if len(body) > max_chars:
        cut = body[:max_chars]
        last_punc = max(cut.rfind("。"), cut.rfind("？"), cut.rfind("！"))
        if last_punc > max_chars // 2:
            cut = cut[: last_punc + 1]
        body = cut + "……"
    return f"【原篇节选 · {title_line}】{body}"


def main():
    ts_file = EP_DIR / "timestamps.json"
    ts = json.loads(ts_file.read_text(encoding="utf-8"))
    dur_s = int(round(ts["duration_sec"]))
    dur_str = f"{dur_s // 60:02d}:{dur_s % 60:02d}"

    diagram_svg = """<svg viewBox="0 0 820 410" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="财富自由革命之路 145 篇高能五期全景与十年验货结构图">
  <defs>
    <linearGradient id="ep02-prism" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#7C3AED"/>
      <stop offset="52%" stop-color="#2563EB"/>
      <stop offset="100%" stop-color="#E11D48"/>
    </linearGradient>
    <linearGradient id="ep02-soft" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7C3AED" stop-opacity="0.14"/>
      <stop offset="50%" stop-color="#2563EB" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#E11D48" stop-opacity="0.14"/>
    </linearGradient>
  </defs>

  <!-- Title Banner -->
  <rect x="20" y="14" width="780" height="50" rx="14" fill="url(#ep02-soft)" stroke="var(--border-strong)" stroke-width="1"/>
  <text x="410" y="37" text-anchor="middle" fill="var(--ink)" font-size="14.5" font-weight="700">《财富自由革命之路》145 篇高能五期全景架构</text>
  <text x="410" y="55" text-anchor="middle" fill="var(--ink-secondary)" font-size="11.5">核心定义：先精神自由 → 再财富自由 → 不为金钱在时间、注意力、情感与尊严上妥协</text>

  <!-- 4 Core Pillar Cards -->
  <g transform="translate(20, 84)">
    <rect x="0" y="0" width="184" height="122" rx="14" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.4"/>
    <rect x="12" y="12" width="58" height="20" rx="10" fill="var(--accent-soft)"/>
    <text x="41" y="26" text-anchor="middle" fill="var(--accent)" font-size="10.5" font-weight="700">第 2/5 讲</text>
    <text x="14" y="54" fill="var(--ink)" font-size="14" font-weight="700">认知重装 · 明道</text>
    <text x="14" y="75" fill="var(--ink-secondary)" font-size="11.5">· 打破单变量穷人思维</text>
    <text x="14" y="93" fill="var(--ink-secondary)" font-size="11.5">· 大通胀与可控负债边界</text>
    <text x="14" y="111" fill="var(--ink-secondary)" font-size="11.5">· 自由选择与迟到的成年礼</text>

    <rect x="198" y="0" width="184" height="122" rx="14" fill="var(--surface)" stroke="var(--sage)" stroke-width="1.4"/>
    <rect x="210" y="12" width="58" height="20" rx="10" fill="var(--sage-soft)"/>
    <text x="239" y="26" text-anchor="middle" fill="var(--sage)" font-size="10.5" font-weight="700">第 3/5 讲</text>
    <text x="212" y="54" fill="var(--ink)" font-size="14" font-weight="700">生活革命 · 体用</text>
    <text x="212" y="75" fill="var(--ink-secondary)" font-size="11.5">· 30 岁前不婚不房不车</text>
    <text x="212" y="93" fill="var(--ink-secondary)" font-size="11.5">· 燕郊房贷与学区房祛魅</text>
    <text x="212" y="111" fill="var(--ink-secondary)" font-size="11.5">· 农耕房族 → 新游牧民族</text>

    <rect x="396" y="0" width="184" height="122" rx="14" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.4"/>
    <rect x="408" y="12" width="58" height="20" rx="10" fill="var(--accent-soft)"/>
    <text x="437" y="26" text-anchor="middle" fill="var(--accent)" font-size="10.5" font-weight="700">第 4/5 讲</text>
    <text x="410" y="54" fill="var(--ink)" font-size="14" font-weight="700">搞钱跃迁 · 知术</text>
    <text x="410" y="75" fill="var(--ink-secondary)" font-size="11.5">· 复利 × 刻意练习 × 选赛道</text>
    <text x="410" y="93" fill="var(--ink-secondary)" font-size="11.5">· 互联网增量与规则制定红利</text>
    <text x="410" y="111" fill="var(--ink-secondary)" font-size="11.5">· 比特币与碳基→硅基趋势</text>

    <rect x="594" y="0" width="186" height="122" rx="14" fill="var(--surface)" stroke="var(--crimson)" stroke-width="1.4"/>
    <rect x="606" y="12" width="58" height="20" rx="10" fill="var(--crimson-soft)"/>
    <text x="635" y="26" text-anchor="middle" fill="var(--crimson)" font-size="10.5" font-weight="700">第 5/5 讲</text>
    <text x="608" y="54" fill="var(--ink)" font-size="14" font-weight="700">防归零 · 防御和解</text>
    <text x="608" y="75" fill="var(--ink-secondary)" font-size="11.5">· 雇侦探式看病 + 商业医保</text>
    <text x="608" y="93" fill="var(--ink-secondary)" font-size="11.5">· 合伙散伙、离婚与大败局</text>
    <text x="608" y="111" fill="var(--ink-secondary)" font-size="11.5">· 不争辩、用结果与父母和解</text>
  </g>

  <!-- Connectors -->
  <line x1="210" y1="206" x2="210" y2="230" stroke="var(--border-strong)" stroke-width="1.5" stroke-dasharray="4 3"/>
  <line x1="610" y1="206" x2="610" y2="230" stroke="var(--border-strong)" stroke-width="1.5" stroke-dasharray="4 3"/>

  <!-- 10-Year Audit Section (2016 vs 2026) -->
  <g transform="translate(20, 232)">
    <!-- Left: Aged Like Wine -->
    <rect x="0" y="0" width="382" height="162" rx="16" fill="var(--surface-subtle)" stroke="var(--sage)" stroke-width="1.3"/>
    <rect x="14" y="14" width="120" height="22" rx="11" fill="var(--sage-soft)"/>
    <text x="74" y="29" text-anchor="middle" fill="var(--sage)" font-size="11" font-weight="700">2016 → 2026 扛住检验</text>
    <text x="16" y="58" fill="var(--ink)" font-size="12.5" font-weight="600">1. 燕郊高杠杆警示（第 50 篇）</text>
    <text x="16" y="75" fill="var(--ink-secondary)" font-size="11">2017 高点 3.3–4 万/㎡ → 近年跌 50%–65%，部分跌超 70%</text>
    <text x="16" y="99" fill="var(--ink)" font-size="12.5" font-weight="600">2. 非线性美元/科技赛道（第 7/8/101 篇）</text>
    <text x="16" y="116" fill="var(--ink-secondary)" font-size="11">英伟达近百倍、BTC 由 $400–$1k 至 $6万–$12.6万 + 现货 ETF</text>
    <text x="16" y="140" fill="var(--ink)" font-size="12.5" font-weight="600">3. 防归零防御体系（医疗/医保/合伙边界）</text>
    <text x="16" y="156" fill="var(--ink-secondary)" font-size="11">远离信息差与情绪勒索，放在当下依然是保命实操</text>

    <!-- Right: Aged Poorly / Traps -->
    <rect x="398" y="0" width="382" height="162" rx="16" fill="var(--surface-subtle)" stroke="var(--crimson)" stroke-width="1.3"/>
    <rect x="412" y="14" width="126" height="22" rx="11" fill="var(--crimson-soft)"/>
    <text x="475" y="29" text-anchor="middle" fill="var(--crimson)" font-size="11" font-weight="700">2016 → 2026 翻车与滤镜</text>
    <text x="414" y="58" fill="var(--ink)" font-size="12.5" font-weight="600">1. 当年明星案例接连折戟</text>
    <text x="414" y="75" fill="var(--ink-secondary)" font-size="11">LendingClub 告别 P2P、乐视 2020 退市、易到被挪用 13 亿倒下</text>
    <text x="414" y="99" fill="var(--ink)" font-size="12.5" font-weight="600">2. 顺风期「激进加杠杆」的时代滤镜</text>
    <text x="414" y="116" fill="var(--ink-secondary)" font-size="11">2016 低利率高增长顺风局 ≠ 当下周期，盲目加杠杆极易反噬</text>
    <text x="414" y="140" fill="var(--ink)" font-size="12.5" font-weight="600">3. 极端破冰话术需理性过滤</text>
    <text x="414" y="156" fill="var(--ink-secondary)" font-size="11">「精致利己」与彻底契约化适合破冰，不可生搬硬套进所有亲密关系</text>
  </g>
</svg>"""

    roadmap = [
        {
            "order": 1,
            "label": "第 1/5 讲 · 导览",
            "title": "全景地图与「十年之约」总成绩单",
            "hint": "145 篇核心骨架 + 2016 vs 2026 神预言与翻车现场验货"
        },
        {
            "order": 2,
            "label": "第 2/5 讲 · 认知篇",
            "title": "反常识操作系统：单变量穷人思维、大通胀与成年礼",
            "hint": "对应原书 010–026、032–039、073–074、145 篇"
        },
        {
            "order": 3,
            "label": "第 3/5 讲 · 生活革命篇",
            "title": "「30 岁前不婚不房不车」十年回看与新游牧民族",
            "hint": "对应原书 040–054、056–058、061–062、116 篇"
        },
        {
            "order": 4,
            "label": "第 4/5 讲 · 搞钱跃迁篇",
            "title": "普通人的非线性跃迁：选赛道、复利、规则红利与硅基趋势",
            "hint": "对应原书 007–008、030–031、059–105、131–143 篇"
        },
        {
            "order": 5,
            "label": "第 5/5 讲 · 防御和解篇",
            "title": "守住钱比赚到钱更难：医疗防返贫、家人边界与旧世界和解",
            "hint": "对应原书 013、021、028–029、090–094、106–129 篇"
        }
    ]

    transcript_blocks = [
        "【全集导览说明】本连载基于《孙宇晨：财富自由革命之路》（2016–2017 年喜马拉雅 52 周完整专栏，001—145 篇，约 114 万字原始转录合订本）强力脱水重组。我们过滤了当年重复开场白、微博抽奖与过时问答，提纯为「高能 5 期」专题，并以「2016—2026 十年之约」为时间轴引入真实历史走势交叉验证。",
        "【高能 5 期篇目映射表】\n· 第 1/5 讲（本期 · 全景导览）：001–018、055、062、144–145 篇\n· 第 2/5 讲（认知篇 · 明道）：010–026、032–039、073–074、145 篇\n· 第 3/5 讲（生活革命篇 · 体用）：040–054、056–058、061–062、116 篇\n· 第 4/5 讲（搞钱跃迁篇 · 知术与终局）：007–008、030–031、059–060、063–089、095–105、131–143 篇\n· 第 5/5 讲（防御和解篇 · 防归零）：013、021、028–029、090–094、106–129 篇",
        load_polished_excerpt("006", 1000),
        load_polished_excerpt("007", 950),
        load_polished_excerpt("011", 950),
        load_polished_excerpt("050", 950),
        load_polished_excerpt("144", 950),
        load_polished_excerpt("145", 900),
    ]
    transcript_blocks = [b for b in transcript_blocks if b]

    ep_data = {
        "slug": "ep02-wealth-freedom-overview",
        "issue_no": "EP.02",
        "type": "book",
        "type_label": "连载 · 导览",
        "date": "2026-11-28",
        "author": "孙宇晨（145 篇全集导览）",
        "title": "孙宇晨《财富自由革命之路》全景地图：十年后复盘 2016 的野心、预言与翻车现场",
        "takeaway": "把孙宇晨 2016–2017 年 145 篇、114 万字专栏《财富自由革命之路》提纯为「高能 5 期」连载。站在十年之约节点用真实市场走势现场验货：拆解财富自由底层定义，对照燕郊楼市/英伟达/比特币神预言与乐视/LendingClub/易到翻车现场。",
        "cover": "./episodes/ep02-wealth-freedom-overview/cover.jpg",
        "audio_url": "./episodes/ep02-wealth-freedom-overview/podcast.mp3",
        "srt_url": "./episodes/ep02-wealth-freedom-overview/podcast.srt",
        "podcast_duration": dur_str,
        "podcast_mode": "客观精讲 · 十年复盘",
        "density": "体量极大 · 全景提纯",
        "transcript_tab_label": "全集导览与核心摘录",
        "series": {
            "id": "wealth-freedom-road",
            "title": "孙宇晨《财富自由革命之路》十年回望",
            "order": 1,
            "total": 5,
            "part_label": "第 1/5 讲 · 导览",
            "roadmap": roadmap
        },
        "diagnostic": {
            "source_length": "145 篇 · 114 万字（52 周专栏全集）",
            "density": "体量极大 · 强力脱水提纯为高能 5 期",
            "podcast_strategy": "客观精讲 + 2016–2026 十年真实新闻复盘"
        },
        "summary": {
            "core_conclusion": "《财富自由革命之路》本质上不是一本暴富秘籍，而是一套写于 2016 年的「反传统个人操作系统」：先通过精神自由厘清价值观，再用非线性赛道放大收益，最后靠医疗与边界防御守住复利不归零。站在十年后的今天回看，听这门课最清醒的姿势是「听逻辑，不造神」——吸干它穿越周期的方法论，同时剔除顺风期加杠杆的时代滤镜。",
            "takeaways": [
                {
                    "title": "财富自由的真正定义：不是「退休躺平」，而是「不为钱做价值观妥协」",
                    "detail": "原书反复纠正一个误区：财富自由不是银行卡里躺着花不完的钱，而是时间、注意力、情感和尊严无需为钱低头。顺序永远是「先精神自由 → 再财富自由 → 放大精神自由」；否则像拆迁或中彩票一样骤富，也会因不懂「与财富做朋友」迅速归零。"
                },
                {
                    "title": "十年神预言 #1：给房子祛魅与「燕郊小王」警示（第 50 篇）",
                    "detail": "2016–2017 年环京楼市狂热冲上 3.3 万–4 万/㎡ 时，孙宇晨公开反对年轻人掏空六个钱包加杠杆接盘燕郊。十年后现实数据验证：燕郊房价自 2017 高点累计跌去 50%–65%，部分高点盘跌超 70%，当年盲目加杠杆者首付亏空。"
                },
                {
                    "title": "十年神预言 #2：非线性赛道筛选与医疗/边界防御体系",
                    "detail": "他在课程中剖析的英伟达（2016 前复权约 $1–$2.5 → 借 AI 算力浪潮涨近百倍）与比特币（2016 年 $400–$1,000 → 2025 突破 $12.6 万、2026 维持 $6 万–$8.5 万并迎来现货 ETF）印证了「寻找零边际成本增量」的选赛道逻辑；同时「雇侦探式看病 + 商业医保 + 合伙先想散伙」至今依然保命。"
                },
                {
                    "title": "硬币另一面：当年明星案例的真实「翻车现场」",
                    "detail": "客观复盘必须直面打脸：课里力荐的美国 P2P 鼻祖 LendingClub 因创始人丑闻与行业崩塌，于 2020 年收购银行彻底告别 P2P；乐视生态 2016 年底资金链断裂、2020 年 A 股退市；共享出行代表易到用车被乐视挪用 13 亿拖垮、陷入挤兑名存实亡。"
                },
                {
                    "title": "听课避坑指南：剔除 2016 顺风期的「加杠杆滤镜」与极端话术",
                    "detail": "2016 年处于移动互联网高增长与全球低利率尾声，「扩大可控负债」「激进策略」在顺风局有效，但在当下经济换挡期盲目照搬极易伤筋动骨。同样，「精致利己」适合用来打破传统道德绑架，但不适合原封不动套进所有亲密关系。"
                }
            ],
            "diagram_svg": diagram_svg,
            "diagram_caption": "图解：《财富自由革命之路》高能五期全景路线与 2016 → 2026 十年真实对照表"
        },
        "logic": {
            "heading": "底层思考逻辑拆解 · 如何客观榨干一份「争议极大」的十年旧课？",
            "steps": [
                {
                    "tag": "01 问题起点",
                    "title": "如何从 114 万字高争议内容里，筛出跨周期的真金？",
                    "detail": "这套 145 篇专栏同时混杂了极度犀利的商业/金融常识、2016 年特有的时代情绪，以及作者鲜明的个人流量风格。如果按「人废言」直接划走会错失极佳的认知框架；如果照单全收又容易掉进过时的周期陷阱。"
                },
                {
                    "tag": "02 视角与隐含前提",
                    "title": "作者站在「个体主义 + 美元/互联网增量」的极速上升象限",
                    "detail": "整套课程的底层假设有三：一是货币长期温和通胀；二是个人摆脱传统家庭/体制束缚后边际回报更高；三是移动互联网与加密资产处于早期红利期。理解了这三个前提，就能瞬间看懂它为何在牛市和新兴赛道极准，而在收缩周期需要加装安全垫。"
                },
                {
                    "tag": "03 推演路径与交叉检验",
                    "title": "「框架归框架，标的归标的」——用十年真实结果做压力测试",
                    "detail": "我们将原书拆解为「明道认知 → 生活减负 → 进攻跃迁 → 守成防御」四步闭环，并把原书所有标志性案例（燕郊房产、英伟达、BTC vs LendingClub、乐视、易到）拉到 2026 年做对照：凡是靠底层供需与防归零纪律成立的都穿越了周期，凡是靠短期泡沫与故事撑起来的都已出清。"
                },
                {
                    "tag": "04 边界与可迁移公式",
                    "title": "剥离造神情结，建立「个人操作系统的版本更新」",
                    "detail": "任何 10 年前的商业方法论都不是圣经，而是需要结合当下利率、就业与家庭现金流不断打补丁的开源代码。后续四期正片会逐一标出哪些观点可以直接落地，哪些需要按 2026 年的现实打折使用。"
                }
            ],
            "formula": "跨周期认知提纯 = 原书底层结构（明道 × 减负 × 跃迁 × 防御） ÷ 时代周期滤镜（高利率/低增长现实校验）"
        },
        "synced_lines": ts["lines"],
        "original_transcript": transcript_blocks
    }

    out_path = EP_DIR / "episode.json"
    out_path.write_text(json.dumps(ep_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} ({len(ts['lines'])} synced lines, duration {dur_str})")


if __name__ == "__main__":
    main()
