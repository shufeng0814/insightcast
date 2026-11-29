#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== 听见逻辑 · InsightCast 本地环境一键初始化 ==="
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "[提示] 未检测到 ffmpeg。请安装："
  echo "  macOS: brew install ffmpeg"
  echo "  Ubuntu/Debian: sudo apt-get install -y ffmpeg"
else
  echo "[OK] ffmpeg 已就绪: $(ffmpeg -version | head -n 1)"
fi

echo ""
echo "初始化完成！激活环境请运行: source .venv/bin/activate"
echo "本地预览网站请运行: python3 scripts/serve.py 8765 ."
