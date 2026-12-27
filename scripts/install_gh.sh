#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/.tools"
VER="2.86.0"
ARCH="linux_amd64"
URL="https://github.com/cli/cli/releases/download/v${VER}/gh_${VER}_${ARCH}.tar.gz"

mkdir -p "$TOOLS"
cd "$TOOLS"
if [[ -x "$TOOLS/gh" ]]; then
  "$TOOLS/gh" --version
  exit 0
fi
echo "下载 GitHub CLI…"
curl -fsSL -o gh.tgz "$URL"
tar -xzf gh.tgz
mv "gh_${VER}_${ARCH}/bin/gh" "$TOOLS/gh"
rm -rf "gh_${VER}_${ARCH}" gh.tgz
"$TOOLS/gh" --version