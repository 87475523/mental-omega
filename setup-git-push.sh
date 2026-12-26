#!/usr/bin/env bash
# 一次性：安装 Git、初始化仓库并推送到 GitHub（需已把 SSH 公钥加到 GitHub）
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
REMOTE="git@github.com:87475523/mental-omega.git"

bash "$REPO_DIR/setup-ssh-github.sh"

if ! command -v git >/dev/null 2>&1; then
  echo "正在安装 git（需要 sudo 密码）..."
  sudo apt-get update
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y git
fi

git config --global user.name "87475523" 2>/dev/null || true
if ! git config --global user.email >/dev/null 2>&1; then
  git config --global user.email "87475523@users.noreply.github.com"
fi

cd "$REPO_DIR"
if [[ ! -d .git ]]; then
  git init -b main
fi
if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "$REMOTE"
else
  git remote set-url origin "$REMOTE"
fi

git add -A
if git diff --cached --quiet; then
  echo "没有新的变更需要提交。"
else
  git commit -m "初始提交：心灵终结单位图鉴"
fi

echo "测试 SSH 连接 GitHub..."
ssh -o StrictHostKeyChecking=accept-new -T git@github.com || true

git push -u origin main
echo "完成：已推送到 $REMOTE"