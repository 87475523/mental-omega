#!/usr/bin/env bash
# 在本机默认浏览器打开 Pages 设置（需已登录 GitHub）。
set -euo pipefail
URL="https://github.com/87475523/mental-omega/settings/pages"
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL"
elif command -v sensible-browser >/dev/null 2>&1; then
  sensible-browser "$URL"
else
  echo "请手动打开: $URL"
fi
echo ""
echo "在页面中：Source 选 Deploy from a branch → Branch: gh-pages → / (root) → Save"