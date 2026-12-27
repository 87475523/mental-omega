#!/usr/bin/env bash
# 在本机启用 GitHub Pages（gh-pages / root）。需已登录 GitHub CLI 或设置 GH_TOKEN。
set -euo pipefail
REPO="87475523/mental-omega"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GH="${GH_BIN:-$ROOT/.tools/gh}"
API="https://api.github.com/repos/$REPO/pages"

if [[ -x "$GH" ]]; then
  if ! "$GH" auth status -h github.com >/dev/null 2>&1; then
    echo "未登录 GitHub。请在打开的浏览器中完成授权（约 30 秒）…"
    "$GH" auth login -h github.com -p ssh -w -s repo,admin:repo_hook
  fi
  TOKEN=$("$GH" auth token)
elif [[ -n "${GH_TOKEN:-}" ]]; then
  TOKEN="$GH_TOKEN"
else
  echo "缺少 GitHub 凭据：请先运行 scripts/install_gh.sh，或 export GH_TOKEN=<有 repo 权限的 PAT>"
  exit 1
fi

payload='{"build_type":"legacy","source":{"branch":"gh-pages","path":"/"}}'

status=$(curl -sS -o /tmp/gh-pages-enable.json -w "%{http_code}" -X POST "$API" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -H "Content-Type: application/json" \
  -d "$payload")

if [[ "$status" == "409" ]]; then
  status=$(curl -sS -o /tmp/gh-pages-enable.json -w "%{http_code}" -X PUT "$API" \
    -H "Authorization: Bearer $TOKEN" \
    -H "Accept: application/vnd.github+json" \
    -H "Content-Type: application/json" \
    -d "$payload")
fi

cat /tmp/gh-pages-enable.json
echo ""
if [[ "$status" != "201" && "$status" != "200" ]]; then
  echo "启用失败 HTTP $status" >&2
  exit 1
fi

echo "已启用。约 1–3 分钟后访问: https://87475523.github.io/mental-omega/"