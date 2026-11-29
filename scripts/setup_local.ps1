$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

Write-Host "=== 听见逻辑 · InsightCast Windows 本地环境一键初始化 ===" -ForegroundColor Cyan
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "[提示] 未检测到 ffmpeg，建议执行: winget install Gyan.FFmpeg" -ForegroundColor Yellow
} else {
    Write-Host "[OK] ffmpeg 已就绪" -ForegroundColor Green
}

Write-Host "`n初始化完成！本地预览请运行: python scripts/serve.py 8765 ." -ForegroundColor Green
