#!/usr/bin/env bash
# 本地预览图鉴（勿双击 index.html，必须通过 HTTP 打开）
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${PORT:-8765}"
cd "$ROOT"
echo "图鉴根目录: $ROOT"
echo "在浏览器打开: http://127.0.0.1:${PORT}/"
echo "按 Ctrl+C 停止"
exec python3 -m http.server "$PORT" --bind 127.0.0.1