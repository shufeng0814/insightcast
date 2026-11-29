# 听见逻辑 · InsightCast

个人专属知识播客与深度笔记静态网站——支持把任意**视频链接**、**音视频文件**或**电子书（EPUB/PDF/TXT）**一键转化为「眼耳分离」的双人播客、毫秒级同步字幕与底层逻辑图文拆解，并直接分享给朋友。

---

## 本地运行（方案 2：走自家网络 IP，直接抓取 YouTube / B站并本地转录）

### 第 1 步：把仓库拉到你的电脑
用 Git 克隆本仓库（或下载整个 `knowledge-podcast-site` 文件夹）到你本地电脑，然后用 **Antigravity 桌面版 / CLI** 打开这个文件夹。

### 第 2 步：一键安装本地依赖（仅首次需要）
- **macOS / Linux**：
  ```bash
  bash scripts/setup_local.sh
  ```
- **Windows (PowerShell)**：
  ```powershell
  .\scripts\setup_local.ps1
  ```
> 首次运行无字幕视频转写时，`faster-whisper` 会自动下载一次轻量语音模型（约 140MB），后续全部本地离线秒转，零 API 费用。

### 第 3 步：日常使用（发链接即可一条龙）
在本地 Antigravity 里打开本项目后，本仓库内置的专属技能 [SKILL.md](.agents/skills/insightcast-workflow/SKILL.md) 会自动生效。以后你只需要发一句话：
- `https://youtu.be/xxxx 帮我做成新一期`
- `把这本 xxx.epub 拆成一期精讲播客`
- `https://www.bilibili.com/video/BVxxxx 这期播客帮我用红蓝对抗风`

本地 Antigravity 会自动完成：**抓字幕 / 下载音频本地 Whisper 转录 → 体检定档 → 图文总结 + 底层逻辑拆解 + 封面图 → 男女双人播客 + 同步字幕 → 自动推送 GitHub Pages 更新公网链接**。

---

## 发布为公网可分享网站（GitHub Pages 免费托管）
本目录是零构建纯静态站：
1. 推送到你的 GitHub 仓库（公开仓库免费支持 GitHub Pages）。
2. 在仓库 `Settings → Pages → Branch` 选择 `main` 分支 `/ (root)` 保存。
3. 约 30 秒后即可获得永久公网网址 `https://<你的用户名>.github.io/<仓库名>/`，每期点击右上角「分享这一期」即可直接发给朋友手机打开收听。

---

## 目录结构
- `index.html` / `styles.css` / `app.js` / `manifest.json`：零构建静态网站前端（支持 PWA 添加到手机主屏幕、深浅色切换、单期分享路由 `?ep=<slug>`）。
- `data/episodes.json`：全站节目索引。
- `episodes/<slug>/`：每期独立资源目录（`episode.json`、`podcast.mp3`、`podcast.srt`、`podcast.lrc`、`cover.jpg`）。
- `scripts/fetch_video.py`：通用内容采集器（视频字幕提取 + 本地 `faster-whisper` 转录兜底 + EPUB/PDF/TXT 解析）。
- `scripts/build_podcast.py`：中文神经语音双人播客合成与毫秒级同步字幕生成脚本。
- `scripts/publish_episode.py`：一键注册新一期并可选 `--push` 自动更新线上站点。
- `.agents/skills/insightcast-workflow/SKILL.md`：固化好的专属工作流技能。
