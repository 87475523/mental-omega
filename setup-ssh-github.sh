#!/usr/bin/env bash
# 配置本机 SSH 使用 GitHub 专用密钥（若尚未写入 ~/.ssh/config）
set -euo pipefail
KEY="$HOME/.ssh/id_ed25519_github"
CFG="$HOME/.ssh/config"

mkdir -p "$HOME/.ssh"
chmod 700 "$HOME/.ssh"

if [[ ! -f "$KEY" ]]; then
  ssh-keygen -t ed25519 -C "87475523@users.noreply.github.com" -f "$KEY" -N ""
fi
chmod 600 "$KEY" "$KEY.pub"

if ! grep -q 'id_ed25519_github' "$CFG" 2>/dev/null; then
  cat >> "$CFG" << 'EOF'

Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github
    IdentitiesOnly yes
EOF
  chmod 600 "$CFG"
fi

echo "=== 将下面整行公钥添加到 GitHub → Settings → SSH and GPG keys → New SSH key ==="
cat "$KEY.pub"
echo
echo "添加完成后测试: ssh -T git@github.com"