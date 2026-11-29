#!/usr/bin/env python3
"""
Assemble episode.json for EP.03, EP.04, EP.05, and EP.06 of
孙宇晨《财富自由革命之路》十年回望 (高能 5 期连载).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH_DIR = ROOT / "work" / "wealth-freedom-series" / "chapters"

SERIES_ID = "wealth-freedom-road"
SERIES_TITLE = "孙宇晨《财富自由革命之路》十年回望"

ROADMAP = [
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
        "hint": "对应原书 013、021、028–029、098、106–129 篇"
    }
]


def load_excerpt(cid: str, max_chars: int = 950) -> str:
    p = CH_DIR / f"{cid}.txt"
    if not p.exists():
        return ""
    raw = p.read_text(encoding="utf-8")
    if "## Polished Transcript" in raw:
        body = raw.split("## Polished Transcript", 1)[1].strip()
    elif "## Raw Transcript" in raw:
        body = raw.split("## Raw Transcript", 1)[1].strip()
        body = re.sub(r"\[\d{2}:\d{2}(?::\d{2})?\]\s*", "", body)
    else:
        body = raw
    body = re.sub(r"\s+", " ", body).strip()
    title_line = raw.splitlines()[0].strip()
    if len(body) > max_chars:
        cut = body[:max_chars]
        last_punc = max(cut.rfind("。"), cut.rfind("？"), cut.rfind("！"))
        if last_punc > max_chars // 2:
            cut = cut[: last_punc + 1]
        body = cut + "……"
    return f"【原篇节选 · {title_line}】{body}"


def load_ts(slug: str):
    ts = json.loads((ROOT / "episodes" / slug / "timestamps.json").read_text(encoding="utf-8"))
    dur_s = int(round(ts["duration_sec"]))
    return ts, f"{dur_s // 60:02d}:{dur_s % 60:02d}"


def build_ep03():
    slug = "ep03-wealth-freedom-mindset"
    ts, dur_str = load_ts(slug)
    diagram_svg = """<svg viewBox="0 0 820 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="认知升级与可控杠杆红线图">
  <defs>
    <linearGradient id="ep03-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7C3AED" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#2563EB" stop-opacity="0.12"/>
    </linearGradient>
  </defs>
  <rect x="20" y="14" width="780" height="46" rx="14" fill="url(#ep03-grad)" stroke="var(--border-strong)" stroke-width="1"/>
  <text x="410" y="42" text-anchor="middle" fill="var(--ink)" font-size="14.5" font-weight="700">大脑操作系统重装：从单变量穷人思维 → 多变量成年人</text>

  <!-- 3 Old vs New Rows -->
  <g transform="translate(20, 76)">
    <rect x="0" y="0" width="248" height="118" rx="14" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.4"/>
    <text x="16" y="28" fill="var(--accent)" font-size="11.5" font-weight="700">01 思维维度升级</text>
    <text x="16" y="54" fill="var(--ink)" font-size="13.5" font-weight="700">单变量阴谋论 → 多变量归因</text>
    <text x="16" y="76" fill="var(--ink-secondary)" font-size="11.5">告别「运气/潜规则/我弱我有理」</text>
    <text x="16" y="96" fill="var(--ink-secondary)" font-size="11.5">学会拆解 X·Y·Z + 周期叠加效应</text>

    <rect x="266" y="0" width="248" height="118" rx="14" fill="var(--surface)" stroke="var(--sage)" stroke-width="1.4"/>
    <text x="282" y="28" fill="var(--sage)" font-size="11.5" font-weight="700">02 价值分配升级</text>
    <text x="282" y="54" fill="var(--ink)" font-size="13.5" font-weight="700">性与权力 → 金钱与自由</text>
    <text x="282" y="76" fill="var(--ink-secondary)" font-size="11.5">脱离血缘/辈分/人情绑架</text>
    <text x="282" y="96" fill="var(--ink-secondary)" font-size="11.5">用合法创富换取平等选择权</text>

    <rect x="532" y="0" width="248" height="118" rx="14" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.4"/>
    <text x="548" y="28" fill="var(--accent)" font-size="11.5" font-weight="700">03 人生主权升级</text>
    <text x="548" y="54" fill="var(--ink)" font-size="13.5" font-weight="700">迟到的真正「成年礼」</text>
    <text x="548" y="76" fill="var(--ink-secondary)" font-size="11.5">自己做决定 + 独自承担后果</text>
    <text x="548" y="96" fill="var(--ink-secondary)" font-size="11.5">交还兜底期待，拿回人生遥控器</text>
  </g>

  <!-- Leverage 10-Year Calibration Box -->
  <g transform="translate(20, 212)">
    <rect x="0" y="0" width="780" height="132" rx="16" fill="var(--surface-subtle)" stroke="var(--crimson)" stroke-width="1.3"/>
    <rect x="16" y="14" width="212" height="22" rx="11" fill="var(--crimson-soft)"/>
    <text x="122" y="29" text-anchor="middle" fill="var(--crimson)" font-size="11" font-weight="700">2016 → 2026「可控负债」十年红线校准</text>
    <text x="16" y="58" fill="var(--ink)" font-size="12.5" font-weight="600">· 正面样板常青：巴菲特低成本保险浮存金（无短期抽贷风险）</text>
    <text x="16" y="80" fill="var(--ink)" font-size="12.5" font-weight="600">· 十年反面反转：2016 夸过的万达 2017–2025 卖掉 80+ 广场去杠杆；美联储 2022–2023 加息 11 次至 5.25%–5.5%</text>
    <text x="16" y="106" fill="var(--accent)" font-size="12" font-weight="700">普通人三道安全补丁：① 极低且固定利率  ② 绝不短债长投/无强平条款  ③ 失业一年现金流依然还得起</text>
  </g>
</svg>"""

    ep = {
        "slug": slug,
        "issue_no": "EP.03",
        "type": "book",
        "type_label": "连载 · 认知篇",
        "date": "2026-11-28",
        "author": "孙宇晨（高能 5 期 · 第 2 讲）",
        "title": "孙宇晨《财富自由革命之路》认知篇：打破单变量穷人思维、大通胀与迟到的成年礼",
        "takeaway": "拆解孙宇晨原书最硬核的「明道」操作系统：如何摆脱单变量阴谋论与应试标准答案思维、理解「从性与权力到金钱与自由」的平等本质，并用万达十年去杠杆与美联储 11 次加息真实新闻，重新校准「可控负债」的生死红线。",
        "cover": f"./episodes/{slug}/cover.jpg",
        "audio_url": f"./episodes/{slug}/podcast.mp3",
        "srt_url": f"./episodes/{slug}/podcast.srt",
        "podcast_duration": dur_str,
        "podcast_mode": "客观精讲 · 十年复盘",
        "density": "高密度 · 认知重装",
        "transcript_tab_label": "对应原书核心摘录",
        "series": {
            "id": SERIES_ID,
            "title": SERIES_TITLE,
            "order": 2,
            "total": 5,
            "part_label": "第 2/5 讲 · 认知篇",
            "roadmap": ROADMAP
        },
        "diagnostic": {
            "source_length": "原书 010–026、032–039、073–074、145 篇",
            "density": "高密度思想骨架 · 融合宏观现实校验",
            "podcast_strategy": "客观精讲 + 万达/美联储十年新闻对照"
        },
        "summary": {
            "core_conclusion": "多数人勤劳却不富有，根源不在不够拼，而在大脑运行着一套「单变量归因 + 依赖兜底」的旧操作系统。合法赚钱是对普通人最平等的自由工具；而面对大通胀与杠杆，过去十年的真实历史证明：真正决定生死的不是敢不敢借钱，而是守不守得住「可控」二字的现金流红线。",
            "takeaways": [
                {
                    "title": "告别「单变量穷人思维」：拒绝用单一阴谋论解释复杂成功",
                    "detail": "习惯把别人成功归结为「运气好/潜规则/有关系」，本质是应试教育留下的单变量标准答案依赖。现实商业社会是多变量（能力×赛道×杠杆×周期）乘积，独立的多变量归因在短视频碎片化时代反而比十年前更稀缺。"
                },
                {
                    "title": "从「性与权力」到「金钱与自由」：金钱是普通人最平等的赎身工具",
                    "detail": "传统熟人社会靠血缘、辈分和权力分配资源（如逼迫女儿给弟弟买房）；而市场经济中金钱不看出身和性别，合法创造价值就能换回选择权。前提是把金钱当作解放自己的工具，而非人生唯一的神。"
                },
                {
                    "title": "十年大反转：从孙宇晨盛赞王健林，看「可控负债」的真实生死线",
                    "detail": "2016 年孙宇晨用万达和巴菲特论证「大通胀时代扩大可控负债」。但 2017–2025 年间，万达被迫卖掉超 80 座万达广场、让出核心商管 60% 控股权；2022–2023 年美联储连续加息 11 次至 5.25%–5.5%。普通人碰杠杆必须满足：低固定利率 + 不短债长投 + 失业一年也能扛住月供。"
                },
                {
                    "title": "迟到的真正「成年礼」：自己做决定，并且独自承担后果",
                    "detail": "成年的标准不是满 18 岁，而是不再享受父母兜底的舒适区、交出人生遥控器。从孙宇晨 9 岁独自去武汉学围棋，到 35 岁女生首次拒绝当原生家庭提款机，敢于「赢了自己吃肉，输了自己扛」，财富自由之路才真正启动。"
                }
            ],
            "diagram_svg": diagram_svg,
            "diagram_caption": "图解：大脑操作系统三维升级与「可控负债」2016–2026 十年红线校准"
        },
        "logic": {
            "heading": "底层思考逻辑拆解 · 为什么「思维模式」先于「赚钱技巧」？",
            "steps": [
                {
                    "tag": "01 问题起点",
                    "title": "为什么很多高学历年轻人懂很多道理，却依然深陷财务焦虑？",
                    "detail": "因为他们在「赚钱」这件事上仍沿用学生时代的单变量思维和依赖长辈兜底的心态，既不敢光明正大谈钱，又看不懂信用货币时代的通胀与风险定价。"
                },
                {
                    "tag": "02 视角与隐含前提",
                    "title": "个体本位 + 信用货币长期通胀前提",
                    "detail": "孙宇晨站在布雷顿森林体系崩塌后的现代金融视角，假设法币长期贬值且个体决策效率高于传统大家族集体主义。"
                },
                {
                    "tag": "03 推演路径与十年检验",
                    "title": "多变量分析 + 历史反转压力测试",
                    "detail": "2020 后全球放水验证了长期通胀逻辑，但 2022–2024 激进加息与万达去杠杆则补齐了原书在「周期收缩期杠杆反噬」上的盲区，让框架从激进版升级为全天候版。"
                },
                {
                    "tag": "04 边界与可迁移公式",
                    "title": "把杠杆锁进安全笼，把选择权握回自己手里",
                    "detail": "无论处于牛市还是调整期，保持多变量冷静归因、拒绝情绪化借贷、做到精神与经济双成年，都是穿越任何宏观周期的底层护身符。"
                }
            ],
            "formula": "真正成年人的财富底层 = 多变量独立归因 × 合法创富选择权 × 有安全垫的可控负债"
        },
        "synced_lines": ts["lines"],
        "original_transcript": [
            "【本讲覆盖原书篇目】019 财富自由观念与知识分子矛盾 / 022 穷人思维下的教育问题 / 023 成功与思维模式 / 025 性与权力 / 026 金钱与自由 / 032 布雷顿森林体系崩塌 / 034 扩大可控负债 / 036 杠杆投资 / 039 自由选择与成年。",
            load_excerpt("022", 950),
            load_excerpt("023", 950),
            load_excerpt("034", 950),
            load_excerpt("039", 950),
        ]
    }
    ep["original_transcript"] = [x for x in ep["original_transcript"] if x]
    (ROOT / "episodes" / slug / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Assembled {slug} ({dur_str}, {len(ts['lines'])} lines)")


def build_ep04():
    slug = "ep04-wealth-freedom-lifestyle"
    ts, dur_str = load_ts(slug)
    diagram_svg = """<svg viewBox="0 0 820 370" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="90后三不主义十年现实对照图">
  <defs>
    <linearGradient id="ep04-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2563EB" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#7C3AED" stop-opacity="0.14"/>
    </linearGradient>
  </defs>
  <rect x="20" y="14" width="780" height="46" rx="14" fill="url(#ep04-grad)" stroke="var(--border-strong)" stroke-width="1"/>
  <text x="410" y="42" text-anchor="middle" fill="var(--ink)" font-size="14.5" font-weight="700">「30 岁前不婚·不房·不车」十年现实对照（2016 → 2026）</text>

  <g transform="translate(20, 78)">
    <!-- Marriage -->
    <rect x="0" y="0" width="248" height="202" rx="15" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.4"/>
    <rect x="14" y="14" width="90" height="20" rx="10" fill="var(--accent-soft)"/>
    <text x="59" y="28" text-anchor="middle" fill="var(--accent)" font-size="10.5" font-weight="700">革命 ① 晚婚</text>
    <text x="16" y="56" fill="var(--ink)" font-size="14" font-weight="700">婚姻 = 严肃合伙人</text>
    <text x="16" y="78" fill="var(--ink-secondary)" font-size="11.5">· 5 大传统生存功能弱化</text>
    <text x="16" y="96" fill="var(--ink-secondary)" font-size="11.5">· 反击女性年龄贬值论</text>
    <line x1="16" y1="112" x2="232" y2="112" stroke="var(--border)" stroke-width="1"/>
    <text x="16" y="132" fill="var(--sage)" font-size="11.5" font-weight="700">十年真实数据验证：</text>
    <text x="16" y="152" fill="var(--ink-secondary)" font-size="11">2016 结婚 1142.8 万对</text>
    <text x="16" y="170" fill="var(--ink-secondary)" font-size="11">2024 跌至 610.6 万对（近腰斩）</text>
    <text x="16" y="188" fill="var(--ink-secondary)" font-size="11">2025 政策刺激微稳至 676.3 万</text>

    <!-- Housing -->
    <rect x="266" y="0" width="248" height="202" rx="15" fill="var(--surface)" stroke="var(--sage)" stroke-width="1.4"/>
    <rect x="280" y="14" width="90" height="20" rx="10" fill="var(--sage-soft)"/>
    <text x="325" y="28" text-anchor="middle" fill="var(--sage)" font-size="10.5" font-weight="700">革命 ② 租房</text>
    <text x="282" y="56" fill="var(--ink)" font-size="14" font-weight="700">农耕房族 → 新游牧民族</text>
    <text x="282" y="78" fill="var(--ink-secondary)" font-size="11.5">· 房子只是看租售比的商品</text>
    <text x="282" y="96" fill="var(--ink-secondary)" font-size="11.5">· 警惕「燕郊小王」高杠杆锁死</text>
    <line x1="282" y1="112" x2="498" y2="112" stroke="var(--border)" stroke-width="1"/>
    <text x="282" y="132" fill="var(--sage)" font-size="11.5" font-weight="700">十年真实数据验证：</text>
    <text x="282" y="152" fill="var(--ink-secondary)" font-size="11">燕郊 2017 高点 3.3–4 万/㎡</text>
    <text x="282" y="170" fill="var(--ink-secondary)" font-size="11">近年累跌 50%–65%（部分跌超70%）</text>
    <text x="282" y="188" fill="var(--ink-secondary)" font-size="11">多校划片+少子化刺破学区泡沫</text>

    <!-- Car -->
    <rect x="532" y="0" width="248" height="202" rx="15" fill="var(--surface)" stroke="var(--crimson)" stroke-width="1.4"/>
    <rect x="546" y="14" width="90" height="20" rx="10" fill="var(--crimson-soft)"/>
    <text x="591" y="28" text-anchor="middle" fill="var(--crimson)" font-size="10.5" font-weight="700">革命 ③ 出行</text>
    <text x="548" y="56" fill="var(--ink)" font-size="14" font-weight="700">不买车 vs 电车新变量</text>
    <text x="548" y="78" fill="var(--ink-secondary)" font-size="11.5">· 燃油车落地贬值 + 耗精力</text>
    <text x="548" y="96" fill="var(--ink-secondary)" font-size="11.5">· 把通勤时间用来学习/决策</text>
    <line x1="548" y1="112" x2="764" y2="112" stroke="var(--border)" stroke-width="1"/>
    <text x="548" y="132" fill="var(--crimson)" font-size="11.5" font-weight="700">十年新变量重算：</text>
    <text x="548" y="152" fill="var(--ink-secondary)" font-size="11">易到倒下、打车补贴时代结束</text>
    <text x="548" y="170" fill="var(--ink-secondary)" font-size="11">国产纯电卷入 7–15 万区间</text>
    <text x="548" y="188" fill="var(--ink-secondary)" font-size="11">按「核心商圈 vs 郊区育儿」算账</text>
  </g>

  <rect x="20" y="298" width="780" height="54" rx="14" fill="var(--surface-subtle)" stroke="var(--border-strong)" stroke-width="1"/>
  <text x="410" y="322" text-anchor="middle" fill="var(--ink)" font-size="13" font-weight="700">核心底色只有四个字：「拒绝早锁」</text>
  <text x="410" y="341" text-anchor="middle" fill="var(--ink-secondary)" font-size="11.5">在个人能力高速爬坡的 20–30 岁，保住现金流与地理流动性，人生容错率才高人一等</text>
</svg>"""

    ep = {
        "slug": slug,
        "issue_no": "EP.04",
        "type": "book",
        "type_label": "连载 · 生活篇",
        "date": "2026-11-28",
        "author": "孙宇晨（高能 5 期 · 第 3 讲）",
        "title": "孙宇晨《财富自由革命之路》生活篇：「30 岁前不婚不房不车」十年回看与新游牧民族",
        "takeaway": "重读孙宇晨当年全网骂声最大的「90 后三不主义」：对照民政部 2016→2025 结婚对数近腰斩、燕郊房价累跌 50%–65% 与学区房退潮、以及易到倒下与国产电车崛起的新变量，看懂年轻人「拒绝早锁」的真正底牌。",
        "cover": f"./episodes/{slug}/cover.jpg",
        "audio_url": f"./episodes/{slug}/podcast.mp3",
        "srt_url": f"./episodes/{slug}/podcast.srt",
        "podcast_duration": dur_str,
        "podcast_mode": "客观精讲 · 十年复盘",
        "density": "高共鸣 · 十年对照",
        "transcript_tab_label": "对应原书核心摘录",
        "series": {
            "id": SERIES_ID,
            "title": SERIES_TITLE,
            "order": 3,
            "total": 5,
            "part_label": "第 3/5 讲 · 生活革命篇",
            "roadmap": ROADMAP
        },
        "diagnostic": {
            "source_length": "原书 040–054、056–058、061–062、116 篇",
            "density": "高话题密度 · 强现实数据对照",
            "podcast_strategy": "客观精讲 + 民政部/楼市/新能源十年变迁"
        },
        "summary": {
            "core_conclusion": "孙宇晨当年最具争议的「30 岁前不结婚、不买房、不买车」，本质并非鼓吹孤独或绝对主义，而是教 20–30 岁正在爬坡的年轻人「拒绝早锁」——别在自己资产和认知最薄弱的时候，被传统剧本提前锁死 30 年现金流与流动性。",
            "takeaways": [
                {
                    "title": "婚姻功能弱化与十年数据验证：从 1,142.8 万对到 610.6 万对",
                    "detail": "原书指出搭伙求生、家务、养老等婚姻传统功能正被现代服务业替代，反击「女性 25 岁贬值论」。十年后民政部真实数据印证了这一趋势：全国结婚登记从 2016 年 1,142.8 万对跌至 2024 年 610.6 万对（2025 年政策刺激回稳至 676.3 万对）。"
                },
                {
                    "title": "「燕郊小王」成穿越时空的预言：从农耕房族转向新游牧民族",
                    "detail": "原书第 50 篇痛批掏空父母积蓄高杠杆买远郊房、每天通勤 4 小时导致「一人买房全家遭殃」。十年后燕郊自 2017 高点累跌 50%–65%，多校划片与出生率下降也让老破小学区房神话退潮，保现金流与地理自由的「新游牧思维」大获全胜。"
                },
                {
                    "title": "「不买车」的 2026 版本更新：易到已死，国产电车改写了算账公式",
                    "detail": "2016 年共享出行补贴大战让打车极便宜，但十年后易到被乐视挪用 13 亿拖垮、网约车补贴退潮；同时国产纯电车杀入 7–15 万区间、每公里电费几分钱。核心商圈单身打车仍最爽，郊区/有娃刚需则需重新精算。"
                },
                {
                    "title": "「三不主义」的温和修正：理性算清底线，但别关上情感心门",
                    "detail": "拒绝将就和早锁是明智的，但也不必把一切亲密关系异化为冷冰冰的商业并购。先看清三观和底线，再放心投入真挚感情，才是成熟版本的生活革命。"
                }
            ],
            "diagram_svg": diagram_svg,
            "diagram_caption": "图解：「90 后三大生活革命」2016 原书主张 vs 2026 十年真实数据对照"
        },
        "logic": {
            "heading": "底层思考逻辑拆解 · 「三不主义」背后真正的金融学原理",
            "steps": [
                {
                    "tag": "01 问题起点",
                    "title": "为什么很多年轻人月薪不低，却在 28 岁前就彻底丧失人生弹性？",
                    "detail": "因为他们在个人成长曲线斜率最陡峭的 20–30 岁，过早做出了三笔不可逆的重资产/重承诺支出（草率婚姻、高杠杆远郊房、面子豪车），把流动性榨干。"
                },
                {
                    "tag": "02 视角与隐含前提",
                    "title": "把「人生前期流动性与期权价值」排在面子消费之前",
                    "detail": "在互联网与大城市高度流动的社会结构中，地理迁徙权、试错资本与注意力带宽，比一套远郊不动产或传统评价体系里的「成家立业」拥有高得多的长期复利。"
                },
                {
                    "tag": "03 推演路径与十年检验",
                    "title": "用 10 年人口、房价与出行成本变迁做动态更新",
                    "detail": "晚婚与远郊房祛魅被 2016–2026 现实剧烈证实；而出行端因共享补贴终结 + 新能源电车价格跳水，从「绝对不买」演化为「按场景算综合时间与现金流账」。"
                },
                {
                    "tag": "04 边界与可迁移公式",
                    "title": "延迟刚性负债，把黄金十年留给自我迭代",
                    "detail": "无论买不买房、结不结婚，决策准绳只有一条：这项承诺是在放大我的自由和幸福感，还是在透支我未来十年的抗风险能力？"
                }
            ],
            "formula": "青年黄金期优势 = 充沛现金流流动性 × 低刚性固定支出 × 随时切换城市与赛道的游牧期权"
        },
        "synced_lines": ts["lines"],
        "original_transcript": [
            "【本讲覆盖原书篇目】040–045 婚姻功能弱化与女性价值 / 047 房子只是普通商品 / 050 小王在燕郊的房子 / 052 户口房子与教育 / 053 游牧民族价值观 / 056–058 90后不买车与共享经济。",
            load_excerpt("041", 950),
            load_excerpt("050", 950),
            load_excerpt("053", 950),
            load_excerpt("056", 950),
        ]
    }
    ep["original_transcript"] = [x for x in ep["original_transcript"] if x]
    (ROOT / "episodes" / slug / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Assembled {slug} ({dur_str}, {len(ts['lines'])} lines)")


def build_ep05():
    slug = "ep05-wealth-freedom-leap"
    ts, dur_str = load_ts(slug)
    diagram_svg = """<svg viewBox="0 0 820 380" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="普通人非线性跃迁与硅基趋势图">
  <defs>
    <linearGradient id="ep05-curve" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0%" stop-color="#2563EB"/>
      <stop offset="55%" stop-color="#7C3AED"/>
      <stop offset="100%" stop-color="#E11D48"/>
    </linearGradient>
    <linearGradient id="ep05-bg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7C3AED" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#E11D48" stop-opacity="0.12"/>
    </linearGradient>
  </defs>
  <rect x="20" y="14" width="780" height="46" rx="14" fill="url(#ep05-bg)" stroke="var(--border-strong)" stroke-width="1"/>
  <text x="410" y="42" text-anchor="middle" fill="var(--ink)" font-size="14.5" font-weight="700">普通人非线性跃迁模型：选赛道 × 规则制定红利 × 硅基化浪潮</text>

  <!-- Left Curve Comparison -->
  <g transform="translate(20, 76)">
    <rect x="0" y="0" width="376" height="174" rx="15" fill="var(--surface)" stroke="var(--border-strong)" stroke-width="1.2"/>
    <text x="16" y="26" fill="var(--ink)" font-size="13" font-weight="700">规则既定（线性内卷）vs 规则制定（指数跃迁）</text>
    <!-- Axes -->
    <line x1="34" y1="146" x2="348" y2="146" stroke="var(--ink-muted)" stroke-width="1.2"/>
    <line x1="34" y1="44" x2="34" y2="146" stroke="var(--ink-muted)" stroke-width="1.2"/>
    <!-- Linear dashed line -->
    <line x1="34" y1="142" x2="338" y2="106" stroke="var(--ink-muted)" stroke-width="1.8" stroke-dasharray="5 4"/>
    <text x="242" y="128" fill="var(--ink-muted)" font-size="11">传统红海：线性涨薪</text>
    <!-- Exponential curve -->
    <path d="M 34 144 Q 180 140 250 100 T 338 48" fill="none" stroke="url(#ep05-curve)" stroke-width="3.2" stroke-linecap="round"/>
    <circle cx="338" cy="48" r="5" fill="#E11D48"/>
    <text x="152" y="64" fill="var(--accent)" font-size="11.5" font-weight="700">规则制定期 + 硅基零边际成本</text>
    <text x="152" y="80" fill="var(--ink-secondary)" font-size="10.5">（蔡崇信/王兴/亚文化/AI 原生赛道）</text>
  </g>

  <!-- Right 5 Rules + Compound -->
  <g transform="translate(414, 76)">
    <rect x="0" y="0" width="386" height="174" rx="15" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.3"/>
    <text x="16" y="26" fill="var(--accent)" font-size="12.5" font-weight="700">进攻心法：刻意练习 + 选赛道五军规</text>
    <text x="16" y="50" fill="var(--ink)" font-size="12" font-weight="600">· 10,000 小时真相：拆解动作 + 高手反馈（告别脑袋撞墙）</text>
    <text x="16" y="72" fill="var(--ink)" font-size="12" font-weight="600">· 复利叠加：横向 1% 微创新 × 纵向 1×50 深耕单赛道</text>
    <text x="16" y="94" fill="var(--ink)" font-size="12" font-weight="600">· 选行业五军规：近拐点 / 20%×10年 / 病毒复制 / 刚需 / 匹配</text>
    <text x="16" y="116" fill="var(--ink)" font-size="12" font-weight="600">· 拥抱不确定性：用 MVP 最小可用产品快速试错演化</text>
    <rect x="14" y="130" width="358" height="30" rx="8" fill="var(--sage-soft)"/>
    <text x="193" y="149" text-anchor="middle" fill="var(--sage)" font-size="11.5" font-weight="700">2026 杠铃校准：主业现金流守下限 + 20% 精力博新大陆上限</text>
  </g>

  <!-- Bottom Silicon / BTC / Neuralink 10-Year Reality -->
  <g transform="translate(20, 268)">
    <rect x="0" y="0" width="780" height="96" rx="15" fill="var(--surface-subtle)" stroke="var(--sage)" stroke-width="1.3"/>
    <text x="16" y="24" fill="var(--sage)" font-size="12" font-weight="700">From It to Bit（碳基 → 硅基）十年科幻变现实：</text>
    <text x="16" y="48" fill="var(--ink)" font-size="12">· 算力与加密：英伟达 2016 前复权 $1–$2.5 → AI 算力近百倍；BTC 由 $400–$1k → $6万–$12.6万 + 美国现货 ETF（守住闲钱与冷钱包铁律）</text>
    <text x="16" y="70" fill="var(--ink)" font-size="12">· 脑机接口成真：原书提及的 Neuralink 于 2024 年 1 月完成首例人体芯片植入，患者意念下棋打游戏，2025 推进「盲视」与机械臂控制</text>
  </g>
</svg>"""

    ep = {
        "slug": slug,
        "issue_no": "EP.05",
        "type": "book",
        "type_label": "连载 · 搞钱篇",
        "date": "2026-11-28",
        "author": "孙宇晨（高能 5 期 · 第 4 讲）",
        "title": "孙宇晨《财富自由革命之路》搞钱篇：普通人的非线性跃迁、选赛道五军规与硅基未来",
        "takeaway": "打通孙宇晨原书「原始积累 + 拥抱不确定性 + 财富流向 + 比特币与硅基未来」全部进攻心法：用刻意练习、选赛道五军规和「规则制定红利」跳出线性内卷，结合 Neuralink 首例人体植入、英伟达/BTC 十年走势与考公热钟摆给出 2026 杠铃策略。",
        "cover": f"./episodes/{slug}/cover.jpg",
        "audio_url": f"./episodes/{slug}/podcast.mp3",
        "srt_url": f"./episodes/{slug}/podcast.srt",
        "podcast_duration": dur_str,
        "podcast_mode": "客观精讲 · 十年复盘",
        "density": "硬核实战 · 全篇进攻",
        "transcript_tab_label": "对应原书核心摘录",
        "series": {
            "id": SERIES_ID,
            "title": SERIES_TITLE,
            "order": 4,
            "total": 5,
            "part_label": "第 4/5 讲 · 搞钱跃迁篇",
            "roadmap": ROADMAP
        },
        "diagnostic": {
            "source_length": "原书 007–008、030–031、059–105、131–143 篇",
            "density": "高密度合并提纯 · 砍掉重复水份",
            "podcast_strategy": "客观精讲 + AI/BTC/Neuralink/考公热十年校准"
        },
        "summary": {
            "core_conclusion": "普通人赚到第一个 100 万并实现阶层跃迁，绝非靠在红海里线性熬时长，而是「刻意练习磨利器 × 选赛道五军规 × 奔向规则尚未写死的硅基新大陆」。站在 2026 经济换挡期，用「稳健主业守下限 + 20% 精力在 AI 与新兴领域做 MVP 试错」的杠铃策略，才是兼顾安全与爆发的最优解。",
            "takeaways": [
                {
                    "title": "刻意练习与双重复利：别拿「脑袋撞墙」冒充一万小时定律",
                    "detail": "没有拆解与高手反馈的机械重复只是原地打转。真正拉开差距的是横向 1% 微创新（英国自行车队）叠加纵向 1×50 复利（在一个高天花板赛道持续深耕，而非换五个行当各干十年）。"
                },
                {
                    "title": "选行业五军规与「规则制定红利」：逃离红海，去边缘亚文化找增量",
                    "detail": "财富永远流向标准还没写死的「规则制定领域」（蔡崇信 500 月薪入阿里、王兴屡败屡战做美团、当年边缘的电竞入亚运与 B 站/抖音反攻主流）。2026 年的对应新大陆正是 AI 原生工作流与出海细分场景。"
                },
                {
                    "title": "「稳定最不稳定」的十年钟摆校准：升级为普通人「杠铃策略」",
                    "detail": "孙宇晨 2016 年痛批铁饭碗与大风厂式稳定，但 2023–2026 年大厂优化与「考公热」证明：收缩期需要防御底牌。别盲目裸辞豪赌，用稳定主业兜底 + 低成本 MVP 试错博取非线性上限。"
                },
                {
                    "title": "From It to Bit 与比特币铁律：十年前的科幻正在变成今日新闻",
                    "detail": "原书引用张首晟「从原子到比特」碳基向硅基迁徙：比特币从几百美元涨至 $6 万–$12.6 万并迎来现货 ETF（但必须守住「闲钱投资 + 自持冷钱包 + 远离合约」铁律）；连原书提及的马斯克 Neuralink 也已在 2024–2025 年完成多例人体脑机接口芯片植入，实现意念下棋与操控光标。"
                }
            ],
            "diagram_svg": diagram_svg,
            "diagram_caption": "图解：规则既定 vs 规则制定财富曲线、选赛道五军规与硅基十年现实进展"
        },
        "logic": {
            "heading": "底层思考逻辑拆解 · 非线性财富跃迁的底层机制",
            "steps": [
                {
                    "tag": "01 问题起点",
                    "title": "同样每天工作 10 小时，为什么有人收入线性爬行，有人呈指数爆发？",
                    "detail": "因为收入不仅取决于个人努力，更取决于你所处行业的「边际复制成本」和「利益分配阶段」——在存量红海里卷，天花板早已被前人焊死。"
                },
                {
                    "tag": "02 视角与隐含前提",
                    "title": "量子不确定性思维 + 硅基零边际成本范式",
                    "detail": "商业世界不是牛顿钟表，而是概率演化场；而任何业务一旦从实体（It/碳基）迁移到数字网络（Bit/硅基），就能突破物理与邓巴数约束实现几何级扩张。"
                },
                {
                    "tag": "03 推演路径与十年检验",
                    "title": "AI 算力、现货 ETF 与脑机接口证实硅基主线，周期波动补齐安全边际",
                    "detail": "英伟达、BTC、Neuralink 十年进展高度印证硅基化大势；而 FTX 暴雷、山寨币归零与考公热回摆，则把「冷钱包、闲钱原则、杠铃策略」从选修课变成保命必修课。"
                },
                {
                    "tag": "04 边界与可迁移公式",
                    "title": "绝不靠押注单一彩票暴富，而是构建「正期望值 MVP 系统」",
                    "detail": "用低成本、可承受损失的多次小步试错去拥抱不确定性，只要下限封死、上限敞开，时间自然会把你推向非线性拐点。"
                }
            ],
            "formula": "非线性跃迁 = 刻意练习复利 × 规则制定期硅基赛道 × 杠铃策略（下限现金流锁死 + 上限 MVP 敞口）"
        },
        "synced_lines": ts["lines"],
        "original_transcript": [
            "【本讲覆盖原书篇目】059–071 复利、刻意练习与选行业 / 075–087 拥抱不确定性与 MVP / 088–095 互联网新世界 / 101–105 比特币本质与区块链 / 131–132 规则制定领域与非线性通道 / 139–140 From It to Bit 碳基与硅基。",
            load_excerpt("075", 950),
            load_excerpt("083", 950),
            load_excerpt("101", 950),
            load_excerpt("131", 950),
            load_excerpt("139", 950),
        ]
    }
    ep["original_transcript"] = [x for x in ep["original_transcript"] if x]
    (ROOT / "episodes" / slug / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Assembled {slug} ({dur_str}, {len(ts['lines'])} lines)")


def build_ep06():
    slug = "ep06-wealth-freedom-defense"
    ts, dur_str = load_ts(slug)
    diagram_svg = """<svg viewBox="0 0 820 370" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="防归零三道盾牌与旧世界和解图">
  <defs>
    <linearGradient id="ep06-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#181826" stop-opacity="0.10"/>
      <stop offset="50%" stop-color="#7C3AED" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#E11D48" stop-opacity="0.14"/>
    </linearGradient>
  </defs>
  <rect x="20" y="14" width="780" height="46" rx="14" fill="url(#ep06-grad)" stroke="var(--border-strong)" stroke-width="1"/>
  <text x="410" y="42" text-anchor="middle" fill="var(--ink)" font-size="14.5" font-weight="700">复利天敌是归零：三道财富护盾 + 与旧世界和解的艺术</text>

  <g transform="translate(20, 78)">
    <!-- Shield 1: Medical -->
    <rect x="0" y="0" width="248" height="178" rx="15" fill="var(--surface)" stroke="var(--sage)" stroke-width="1.4"/>
    <rect x="14" y="14" width="96" height="20" rx="10" fill="var(--sage-soft)"/>
    <text x="62" y="28" text-anchor="middle" fill="var(--sage)" font-size="10.5" font-weight="700">护盾 ① 医疗健康</text>
    <text x="16" y="56" fill="var(--ink)" font-size="14" font-weight="700">雇侦探破案 + 做健康 CEO</text>
    <text x="16" y="78" fill="var(--ink-secondary)" font-size="11.5">· 为诊断准确率与黄金时间付费</text>
    <text x="16" y="96" fill="var(--ink-secondary)" font-size="11.5">· 疑难重病必找第二诊疗意见</text>
    <text x="16" y="114" fill="var(--ink-secondary)" font-size="11.5">· 不与父母硬刚安慰剂疗法</text>
    <line x1="16" y1="128" x2="232" y2="128" stroke="var(--border)" stroke-width="1"/>
    <text x="16" y="148" fill="var(--sage)" font-size="11" font-weight="700">十年验证：百万医疗险 + 全国</text>
    <text x="16" y="164" fill="var(--sage)" font-size="11" font-weight="700">「惠民保」参保数亿，低成本防返贫</text>

    <!-- Shield 2: Business & Debt -->
    <rect x="266" y="0" width="248" height="178" rx="15" fill="var(--surface)" stroke="var(--crimson)" stroke-width="1.4"/>
    <rect x="280" y="14" width="96" height="20" rx="10" fill="var(--crimson-soft)"/>
    <text x="328" y="28" text-anchor="middle" fill="var(--crimson)" font-size="10.5" font-weight="700">护盾 ② 事业止损</text>
    <text x="282" y="56" fill="var(--ink)" font-size="14" font-weight="700">史玉柱《大败局》警示</text>
    <text x="282" y="78" fill="var(--ink-secondary)" font-size="11.5">· 严禁抽干主业现金流填无底洞</text>
    <text x="282" y="96" fill="var(--ink-secondary)" font-size="11.5">· 拒绝无限连带担保与义气借贷</text>
    <text x="282" y="114" fill="var(--ink-secondary)" font-size="11.5">· 业务隔离，永远留足逃生舱</text>
    <line x1="282" y1="128" x2="498" y2="128" stroke="var(--border)" stroke-width="1"/>
    <text x="282" y="148" fill="var(--crimson)" font-size="11" font-weight="700">十年镜鉴：史玉柱近年仍因担保</text>
    <text x="282" y="164" fill="var(--crimson)" font-size="11" font-weight="700">遭遇冻结，止损纪律是一辈子功课</text>

    <!-- Shield 3: Boundaries -->
    <rect x="532" y="0" width="248" height="178" rx="15" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.4"/>
    <rect x="546" y="14" width="96" height="20" rx="10" fill="var(--accent-soft)"/>
    <text x="594" y="28" text-anchor="middle" fill="var(--accent)" font-size="10.5" font-weight="700">护盾 ③ 合伙边界</text>
    <text x="548" y="56" fill="var(--ink)" font-size="14" font-weight="700">合伙前先想好怎么散伙</text>
    <text x="548" y="78" fill="var(--ink-secondary)" font-size="11.5">· 警钟：土豆网/周亚辉/真功夫</text>
    <text x="548" y="96" fill="var(--ink-secondary)" font-size="11.5">· 拒绝给出「兜不住底」的承诺</text>
    <text x="548" y="114" fill="var(--ink-secondary)" font-size="11.5">· 亲戚借钱立规矩、帮忙看能力</text>
    <line x1="548" y1="128" x2="764" y2="128" stroke="var(--border)" stroke-width="1"/>
    <text x="548" y="148" fill="var(--accent)" font-size="11" font-weight="700">普通人同理：声誉、前途与家庭</text>
    <text x="548" y="164" fill="var(--accent)" font-size="11" font-weight="700">情绪稳定，同样是核心财富资产</text>
  </g>

  <!-- Reconciliation Footer -->
  <rect x="20" y="274" width="780" height="78" rx="16" fill="var(--surface-subtle)" stroke="var(--accent)" stroke-width="1.3"/>
  <text x="410" y="302" text-anchor="middle" fill="var(--accent)" font-size="13.5" font-weight="700">终极智慧：与旧世界、与父母「和解的艺术」</text>
  <text x="410" y="324" text-anchor="middle" fill="var(--ink)" font-size="12">嘴上和解 · 行动独立 · 用 5–10 年后从容富足的结果代替餐桌辩论</text>
  <text x="410" y="343" text-anchor="middle" fill="var(--ink-secondary)" font-size="11">代际观念差异从来不是靠吵架说服的，当你活得足够好且有底气托住家人时，尊重自然会到来</text>
</svg>"""

    ep = {
        "slug": slug,
        "issue_no": "EP.06",
        "type": "book",
        "type_label": "连载 · 收官篇",
        "date": "2026-11-28",
        "author": "孙宇晨（高能 5 期 · 第 5 讲）",
        "title": "孙宇晨《财富自由革命之路》防御篇：医疗防返贫、家人边界、史玉柱《大败局》与和解",
        "takeaway": "高能 5 期收官压轴：拆解孙宇晨原书最保命的「防归零防御体系」——像雇侦探破案一样看病（对照十年百万医疗险与惠民保普及）、史玉柱《大败局》与担保警示、土豆网/周亚辉合伙与家人边界，以及用结果跟父母和解的最高情商智慧。",
        "cover": f"./episodes/{slug}/cover.jpg",
        "audio_url": f"./episodes/{slug}/podcast.mp3",
        "srt_url": f"./episodes/{slug}/podcast.srt",
        "podcast_duration": dur_str,
        "podcast_mode": "客观精讲 · 十年复盘",
        "density": "压轴保命 · 收官闭环",
        "transcript_tab_label": "对应原书核心摘录",
        "series": {
            "id": SERIES_ID,
            "title": SERIES_TITLE,
            "order": 5,
            "total": 5,
            "part_label": "第 5/5 讲 · 防御和解篇",
            "roadmap": ROADMAP
        },
        "diagnostic": {
            "source_length": "原书 013、021、028–029、098、106–129 篇",
            "density": "极高实操价值 · 穿越周期保命篇",
            "podcast_strategy": "客观精讲 + 惠民保普及/史玉柱近年风波复盘"
        },
        "summary": {
            "core_conclusion": "复利曲线最怕中途乘以零。赚到钱只是上半场，真正让财富自由站稳脚跟的，是提前搭好「医疗保险防返贫 + 隔离连带担保 + 合伙先想散伙」三道护盾，并用「嘴上和解、行动独立、结果说话」的成熟心法化解与父母和旧世界的摩擦。",
            "takeaways": [
                {
                    "title": "「雇私家侦探式看病」与商业医保：十年前的超前预言已成全民刚需",
                    "detail": "看病买单的是医生的诊断准确率与黄金救治时间，不是药片成本。原书呼吁「做自己健康的 CEO」并早配商业医疗险；十年间「百万医疗险 + 各地政府指导的惠民保（可带病投保、参保数亿人次）」爆发普及，花几百元就能筑起防大病返贫盾牌。"
                },
                {
                    "title": "史玉柱《大败局》的跨周期警示：现金流隔离与拒绝无限连带担保",
                    "detail": "当年史玉柱因盲目盖巨人大厦抽干主业现金流而崩盘；耐人寻味的是，翻身之后他近年仍因替人做巨额连带担保遭遇股权冻结。证明「严控担保与现金流隔离」是不论身价多高都要守一辈子的纪律。"
                },
                {
                    "title": "合伙与家庭边界：先想好怎么散伙，绝不给出「兜不住底」的承诺",
                    "detail": "从土豆网王微上市前夜离婚错失头把交椅、周亚辉 70 亿股权分割，到真功夫内斗与普通人的职场家庭风波——提前把股权、借钱与资助边界说清楚，不给彼此无法兑现的「无限兜底期待」，亲情与合作反而最稳固。"
                },
                {
                    "title": "全书最高情商的一课：与父母和旧世界「和解的艺术」",
                    "detail": "个人主义和理性边界在传统餐桌上过于锋利，试图用辩论改造五六十岁长辈的三观只会两败俱伤。最高阶的解法是「哄好情绪、停止争辩、悄悄独立」，用 5–10 年后健康富足、能托住家人的真实结果赢得发自内心的尊重。"
                }
            ],
            "diagram_svg": diagram_svg,
            "diagram_caption": "图解：防归零三道财富护盾（医疗/止损/边界）与旧世界和解闭环"
        },
        "logic": {
            "heading": "底层思考逻辑拆解 · 为什么防御与和解才是财富自由的终点？",
            "steps": [
                {
                    "tag": "01 问题起点",
                    "title": "为什么很多聪明人赚过第一桶金，最后却依然返贫或陷入家庭内耗？",
                    "detail": "因为进攻靠敏锐与勇气，守成靠系统边界与风险对冲；缺乏医疗保险、法律契约和情感边界，任何一次黑天鹅都能让十年复利一夜清零。"
                },
                {
                    "tag": "02 视角与隐含前提",
                    "title": "乘法思维（任一项为 0 则总资产归零）+ 低摩擦沟通经济学",
                    "detail": "将健康、声誉、婚姻稳定性、企业现金流全部纳入广义资产负债表管理；同时承认代际认知鸿沟不可靠口头辩论消除，必须降低无效情感内耗。"
                },
                {
                    "tag": "03 推演路径与十年检验",
                    "title": "普惠医保补齐下限，真实商业风波强化契约意识",
                    "detail": "过去十年百万医疗险与惠民保让普通人极低成本获得了原书强调的「风险转移杠杆」；而多位明星企业家的担保与离婚风波持续验证着边界纪律的重要性。"
                },
                {
                    "tag": "04 边界与可迁移公式",
                    "title": "外圆内方：边界清晰如铁，对亲人沟通温柔如水",
                    "detail": "至此五期形成完整闭环——明道立心、生活减负、硅基跃迁、防御守成、温柔和解，构成一套可随时代打补丁的个人财富操作系统。"
                }
            ],
            "formula": "长久财富自由 = 进攻复利 × （1 - 医疗/担保/内耗归零概率） × 低摩擦结果和解力"
        },
        "synced_lines": ts["lines"],
        "original_transcript": [
            "【本讲覆盖原书篇目】021 财富自由与和解艺术 / 028–029 背负家庭的女孩与兜底义务 / 098 吴晓波与《大败局》 / 106–115 雇侦探式看病、安慰剂与医疗保险 / 117–123 合伙先想散伙、离婚教训与家人和解。",
            load_excerpt("021", 950),
            load_excerpt("029", 950),
            load_excerpt("107", 950),
            load_excerpt("117", 950),
            load_excerpt("118", 950),
        ]
    }
    ep["original_transcript"] = [x for x in ep["original_transcript"] if x]
    (ROOT / "episodes" / slug / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Assembled {slug} ({dur_str}, {len(ts['lines'])} lines)")


def main():
    for slug, fn in [
        ("ep03-wealth-freedom-mindset", build_ep03),
        ("ep04-wealth-freedom-lifestyle", build_ep04),
        ("ep05-wealth-freedom-leap", build_ep05),
        ("ep06-wealth-freedom-defense", build_ep06),
    ]:
        if (ROOT / "episodes" / slug / "timestamps.json").exists():
            fn()
        else:
            print(f"Skipping {slug} (timestamps.json not ready yet)")


if __name__ == "__main__":
    main()
