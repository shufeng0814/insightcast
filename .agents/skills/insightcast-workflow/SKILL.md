---
name: insightcast-workflow
description: 将任意视频链接、音视频文件或电子书（EPUB/PDF/TXT）一键转化为「眼耳分离」的逐字原文、结构化图文总结（含独立底层思考逻辑拆解与逻辑图）、自然双人男女播客 MP3 与毫秒级同步字幕，并自动发布更新到个人静态播客网站（听见逻辑 · InsightCast）。
---

# InsightCast 知识播客自动化工作流

当用户提供一个**视频链接**（YouTube / B站 / 播客等）、**音视频文件**或**电子书/长文**，要求生成转录、深度图文总结与双人男女播客并更新到个人网站时，严格按照以下 5 步执行：

## 第 1 步：获取原文与转录
运行项目内的通用抓取/转录脚本（优先字幕，无字幕自动回落本地 `faster-whisper` 语音转写；本地电子书自动解析章节）：
```bash
python3 scripts/fetch_video.py "<URL或文件路径>" work/<slug> --whisper-model base
```
- 产出：`work/<slug>/fetched.json` 与 `work/<slug>/transcript.txt`（或 `book_text.txt`）。
- 整理出清晰分段、去口癖错字的原文稿，供站点「原文逐字稿 / 章节导览」标签页使用。

## 第 2 步：智能体检与动态路由（拒绝注水，也拒绝硬拔高）
阅读原文后，先评估 **「原始内容体量 × 有效信息密度 × 题材类型」**，在开场和详情页顶部填写 3 项体检卡，并按矩阵决定篇幅：

| 画像 | 图文策略 | 播客时长策略 |
| :--- | :--- | :--- |
| **短小精悍**（短时长 × 高密度） | 反向展开：补全作者省略的隐含前提、推导链条与案例 | 5～8 分钟（可略长于原视频） |
| **硬核长课 / 电子书**（长时长 × 高密度） | 分层架构：总览结论 + 完整思维模型图 + 分模块拆解（大部头书可拆 3～6 集连载） | 12～18 分钟（或分集连载） |
| **水分偏多**（长时长 × 低密度） | 强力脱水：过滤 80% 废话，捞出 3～5 个核心洞察并诚实标注水分偏高 | 5～8 分钟高密度提纯 |
| **轻度快餐 / 标题党**（短时长 × 低密度） | 极简排雷：一页卡片给出观点 + 直接指出逻辑缺口，**绝不强行拔高** | 2～4 分钟极速版 |

## 第 3 步：眼耳分离内容生成

### A. 给眼睛看 · 图文总结（模块化）
- **模块一｜核心要点与结论**：高密度核心结论 + 3～6 条结构化要点 + 一张清晰无乱码的 **内联 SVG 逻辑结构图**（使用网站 CSS 变量 `var(--surface)`、`var(--accent)`、`var(--sage)`，适配深浅色模式）。
- **模块二｜底层思考逻辑拆解（独立可折叠区块）**：
  - 固定 4 步：`01 问题起点` → `02 视角与隐含前提` → `03 推演路径与方法论` → `04 边界与可迁移公式`。
  - 若视频本身属于纯知识科普/故事或偏浅内容，拆解「事件本身的内在因果」或诚实做「逻辑体检」，不生搬硬套。
- **封面插画**：使用 `generate_image` 生成 16:9 **Apple Keynote / visionOS 3D 透明液态玻璃风**极简静物视觉（干净珠光白底 + 透明磨砂玻璃雕塑 + 紫/蓝/黑/绯红折射光效与细腻焦散，严禁画面中出现任何文字），保存至 `episodes/<slug>/cover.jpg`。

### B. 给耳朵听 · 双人男女播客（默认 10 分犀利毒舌 × 内容本位）
- **默认视角**：纯内容沉浸本位 + **10 分犀利毒舌手术刀**——把知识、故事、案例和干货本身用大白话聊透聊生动，专挑现代人的滤镜、自欺、虚荣税与伪科学鸡汤往深处扎；**不端鸡汤、不搞老师腔说教、不跳戏硬分析 UP 主、不挑起性别/地域对立**（靶子永远对准人性机制、算法与人类错觉）。
- **主播设定**：女声 `小桑`（`F`）+ 男声 `布拿拿`（`M`）——两人真拆台、真反扣，不做一唱一和的捧哏；一方刚想给某件事找体面台阶，另一方立刻递刀子捅穿。
- **去 AI 味 & 毒舌节奏铁律**：
  - 禁止机械报菜名与教科书过场词（绝不说“第一点、第二点、总结来说、最让我震撼的是、还有一个天大的误会”）；
  - 必须有自然接话、刺痛反问、生活化毒辣类比（如“跟公关部签保密协议”“拿超常刺激灌电路”）；
  - 单轮发言严格控制在 **2～4 句短句（约 60–140 字）**，保持快节奏短刀交锋与呼吸感。
- 将脚本保存至 `episodes/<slug>/script.json`，运行语音合成与同步字幕脚本：
```bash
python3 scripts/build_podcast.py episodes/<slug>/script.json episodes/<slug>
```
- 自动生成 `podcast.mp3`、`timestamps.json`、`podcast.srt`、`podcast.lrc`。

## 第 4 步：组装单期数据并发布上线
1. 结合 `timestamps.json` 的 `lines` 与图文总结、SVG 图解、原文稿，写入 `episodes/<slug>/episode.json`。
2. 注册进全站索引（如已配置 GitHub 远程仓并需发布到公网 GitHub Pages，附加 `--push`）：
```bash
python3 scripts/publish_episode.py <slug> --push
```
3. 返回给用户：3 行体检卡总结 + 网站单期直达分享链接（`?ep=<slug>`）+ 本地音频/字幕文件路径。

---

## 特别模式：英文长播客中文精读 + 证据分级核查（Fact-Check）+ X Thread

当素材是**英文长播客 / 英文高密度访谈**（如 All-In、Lex Fridman、Dwarkesh、Acquired、Huberman 等），或用户要求「精读 + 事实核查 + 适合发 X」时，在标准 4 步之外启用以下增强规范：

1. **实时联网事实核查（Fact-Check）**：
   - 挑出原片中最具争议性、数字最惊人或已过验证窗口的 **5～7 个具体说法**；
   - 必须通过权威一手信源（官方公告、NASA/SEC/监管报告、论文/物理定律、主流财经媒体）核实，并检查从原片发布日到今天的最新兑现进展；
   - **客观中立红线**：只摆证据强弱与原始口径差异，**绝不使用主观定性或诽谤性字眼**；统一分为 3 级：
     - `verified`（`强证据支持`）
     - `nuanced`（`部分成立 · 有前提`）
     - `caution`（`存在夸大 · 有瓶颈/待验证`）
   - 遵守版权边界：仅摘录简短核心原句并附原片时间戳链接（`https://youtu.be/<id>?t=<sec>`），绝不整篇照搬原文。
2. **「听感优先 + 无痛核查」产品规范**：
   - 在 `episode.json` 中写入 `fact_checks` 数组（字段：`id`, `grade`, `grade_label`, `pill_badge`, `pill_note`, `claim`, `verdict`, `source_ts`, `source_ts_url`, `source_label`, `source_url`, `audio_start_ms`, `audio_end_ms`）；
   - 页面不增加多余标签页，在 `图文总结` 中渲染「事实核查 · 证据分级账本」，并在播放对应核查段落时自动浮出轻量磨砂玻璃胶囊（听众可点「查看证据」直达卡片且不打断播放，不点则自然隐去）；
   - 播客脚本兼顾 **45% 情绪/故事张力**（人物趣事、幽默吐槽、画面感）+ **开场 25 秒预告钩子** + **硬核证据核查**，绝不念成枯燥研报。
3. **自动附赠 X (Twitter) Thread 草稿**：
   - 交付单期时，同步给出一套可直接发布到 X 的 **6～8 条中英混排短推文串**（首条钩子 + 核查评分表 + 2～3 个最反常识核查发现 + 尾条导流至 InsightCast 单期收听链接）。

---

## 四引擎省额度总指挥流水线（默认启用）

凡处理长文/多篇转录/长视频（原始语料 ≥ 1 万字）或批量连载制作，先调用 `ai-commander-bridge` 的 `check_commander_status` 确认就绪，并严格按 **80/20 省额度且保住主笔味道** 分工执行（共享工作区 `/Users/shufengshi/workspace/podcast-factory`）：

1. **长文吞吐与去毒抽卡 → DeepSeek (`delegate_to_deepseek`, `deepseek-v4-flash`)**
   - 将原始素材拷入 `01_raw/<slug>/`，委托 DeepSeek 提纯为 2,500–3,500 字高密度「原创弹药库」输出至 `03_cards/<slug>_ammo.md`（主模型不直接读几万字原稿）。
   - 若涉及高争议素材「洗稿重构」：要求 DeepSeek 彻底清除原博主 IP、卖课引流、性别/地域地图炮、打分物化、PUA 黑话与粗口；保留最反直觉的机制与隐喻，**靶子从「攻击人群」切换为「解剖机制、算法与人类错觉」**。
2. **灵魂双人剧本 → 主模型（Antigravity）亲写**
   - 仅阅读 DeepSeek 产出的弹药库，亲手撰写 40–60 轮小桑（`F`）× 布拿拿（`M`）口语剧本写入 `episodes/<slug>/script.json` 并同步副本至 `podcast-factory/04_drafts/<slug>_script.json`。
   - 保持男女双视角自嘲、短句交锋、生活化隐喻与 10 分锋利度，绝不写鸡汤。
3. **结构化笔记 & SVG 图谱 → Codex (`delegate_to_codex`, `gpt-6.2-sol`)**
   - 与 MiniMax 语音合成**并行**触发，委托 Codex 读取 `04_drafts/<slug>_script.json` 与 `03_cards/<slug>_ammo.md`，输出纯 JSON（无 Markdown 围栏）至 `05_final/<slug>_notes.json`（含 `takeaway`、5 条带 `line_idx` 的 `takeaways`、`diagram_svg`、4 步 `logic`、`formula`、5 张自查卡片）。
4. **合成、封面、验收与发布 → Antigravity 总控**
   - 并行用 `image-generator` 生成 16:9 Apple visionOS 透明液态玻璃无文字封面；执行 MiniMax 压音、组装 `episode.json`、浏览器实拍与听感抽检后推送 GitHub Pages。

## 双声线与音频母带工程红线

- **双声线默认配置**（均走 `scripts/build_podcast.py` 44.1kHz 无损 FLAC 直出 → 单次 128k 单声道 MP3）：
  - `mm_bestie`（`轻松对谈` → `podcast.mp3`）：`Chinese (Mandarin)_Warm_Bestie` + `Chinese (Mandarin)_Gentleman`
  - `mm_radio`（`深夜电台` → `podcast_radio.mp3`）：`Chinese (Mandarin)_Gentle_Senior` (`1.02`) + 主理人永久克隆音色 `insightcast-shufeng-v2-clean` (`speed: 0.99`, `pitch: 0`, 单轨 `afftdn=nf=-28:tn=1,equalizer=f=3400:width_type=q:width=1.4:g=1.5`)
- **防杂音 / 防爆破铁律**：
  - 总母带强制使用 **`loudnorm=I=-16:TP=-1.5:LRA=11`**，**严禁使用 `dynaudnorm`**（会在克隆声句间抽气放大底噪）。
  - 逐句裁剪必须保留 `highpass=f=80` + 首尾 `12ms / 18ms` 微淡入淡出，消除 `b/p` 喷麦与拼接爆音。
  - 若未来重新克隆音色：先调 `v1/voice_clone` 出免费试听，确认满意后再用 `t2a_v2` 永久锁定；参考干声严禁预先叠加高音提亮 EQ（避免夹嗓子）。

## 公开区、私人空间与发布前硬验收清单

- **公开 vs 私人空间权限**：
  - 公开集注册在 `data/episodes.json`，编号严格连续（`EP.08`、`EP.09`…）；
  - 私密/预存集注册在 `data/private_episodes.json` 且其 `episode.json` 必须含 `"private": true`（纯私藏用 `私藏 01–05`，连载预存集保持原序号，对外自动渲染为「待更」并拦截直链，主人通过 `?key=ic-my-928` 或 5 连点页脚解锁）。
- **推送 GitHub Pages 前 4 项必检**：
  1. **SVG 变量零错误**：严禁使用未定义的 `--surface-solid` / `--bg-subtle`，只允许使用 `--surface-subtle`、`--surface`、`--border`、`--ink`、`--ink-secondary`、`--ink-muted`。
  2. **视觉实拍**：用 Range 支持的本地服务 `scripts/serve.py` + Chrome DevTools `take_screenshot` 实看 SVG 观感，确认零控制台报错、无横向溢出、双声线逐句对齐切换正常。
  3. **音频抽检**：`ffprobe` 校验 44.1kHz/128k/mono，并用 `read_file` 抽听新生成音轨开头/结尾确认无底噪与爆音。
  4. **仓库洁净**：推送前删除 `episodes/<slug>/_tts_tmp_*`，绝不提交 `.env` 或泄露密钥。
