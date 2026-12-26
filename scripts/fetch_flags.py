#!/usr/bin/env python3
"""已弃用：请使用 process_flags_from_screenshots.py 处理用户提供的截图。"""
from __future__ import annotations

import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "flags"
OUT.mkdir(parents=True, exist_ok=True)

# flagcdn _iso codes
REMOTE = {
    "us.png": "https://flagcdn.com/w640/us.png",
    "eu.png": "https://flagcdn.com/w640/eu.png",
    "jp.png": "https://flagcdn.com/w640/jp.png",
    "ru.png": "https://flagcdn.com/w640/ru.png",
    "cn.png": "https://flagcdn.com/w640/cn.png",
    "cu.png": "https://flagcdn.com/w640/cu.png",
}

SVG_CUSTOM = {
    "allied.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#1e3a8a" width="640" height="400"/>
  <circle cx="520" cy="200" r="90" fill="none" stroke="#93c5fd" stroke-width="6"/>
  <circle cx="520" cy="200" r="12" fill="#bfdbfe"/>
  <text x="48" y="220" fill="#dbeafe" font-family="sans-serif" font-size="42" font-weight="700">ALLIED</text>
</svg>""",
    "soviet.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#b91c1c" width="640" height="400"/>
  <rect x="180" y="120" width="280" height="160" fill="none" stroke="#fbbf24" stroke-width="10"/>
  <text x="200" y="215" fill="#fef3c7" font-family="sans-serif" font-size="38" font-weight="700">CCCP</text>
</svg>""",
    "coalition.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#0f172a" width="640" height="400"/>
  <rect x="40" y="40" width="260" height="120" fill="#1d4ed8"/>
  <rect x="340" y="40" width="260" height="120" fill="#dc2626"/>
  <text x="48" y="300" fill="#e2e8f0" font-family="sans-serif" font-size="34" font-weight="600">同盟国联军</text>
</svg>""",
    "epsilon.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#581c87"/><stop offset="100%" stop-color="#1e1b4b"/>
  </linearGradient></defs>
  <rect fill="url(#g)" width="640" height="400"/>
  <text x="300" y="220" fill="#e9d5ff" font-family="serif" font-size="120" text-anchor="middle">ψ</text>
</svg>""",
    "psicorp.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#4c1d95" width="640" height="400"/>
  <circle cx="320" cy="200" r="100" fill="none" stroke="#c4b5fd" stroke-width="8"/>
  <text x="320" y="225" fill="#ede9fe" font-family="serif" font-size="88" text-anchor="middle">ψ</text>
  <text x="32" y="360" fill="#ddd6fe" font-family="sans-serif" font-size="28">心灵军团</text>
</svg>""",
    "scorpion.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#3f1a0a" width="640" height="400"/>
  <path d="M320 80 L380 280 L260 280 Z" fill="#ea580c"/>
  <text x="32" y="360" fill="#fed7aa" font-family="sans-serif" font-size="28">天蝎组织</text>
</svg>""",
    "hqguard.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#1e1b4b" width="640" height="400"/>
  <rect x="240" y="100" width="160" height="200" fill="#312e81" stroke="#a78bfa" stroke-width="6"/>
  <polygon points="320,60 400,100 240,100" fill="#6366f1"/>
  <text x="32" y="360" fill="#c7d2fe" font-family="sans-serif" font-size="28">总部守卫</text>
</svg>""",
    "foehn.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#042f2e" width="640" height="400"/>
  <path d="M0 200 Q160 80 320 200 T640 200 V400 H0Z" fill="#14b8a6" opacity="0.55"/>
  <text x="32" y="360" fill="#99f6e4" font-family="sans-serif" font-size="32">焚风反抗军</text>
</svg>""",
    "haihead.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#0c4a6e" width="640" height="400"/>
  <path d="M120 280 L320 100 L520 280 Z" fill="none" stroke="#38bdf8" stroke-width="12"/>
  <text x="32" y="360" fill="#bae6fd" font-family="sans-serif" font-size="28">狂鲨先锋</text>
</svg>""",
    "wings.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#134e4a" width="640" height="400"/>
  <ellipse cx="320" cy="200" rx="180" ry="60" fill="none" stroke="#5eead4" stroke-width="10"/>
  <text x="32" y="360" fill="#ccfbf1" font-family="sans-serif" font-size="28">科洛尼亚侧翼</text>
</svg>""",
    "bastion.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#1c1917" width="640" height="400"/>
  <rect x="200" y="120" width="240" height="180" fill="#44403c" stroke="#a8a29e" stroke-width="8"/>
  <text x="32" y="360" fill="#e7e5e4" font-family="sans-serif" font-size="28">最后堡垒</text>
</svg>""",
    "neutral.svg": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">
  <rect fill="#334155" width="640" height="400"/>
  <text x="320" y="215" fill="#cbd5e1" font-family="sans-serif" font-size="36" text-anchor="middle">NEUTRAL</text>
</svg>""",
}


def main() -> None:
    for name, url in REMOTE.items():
        dest = OUT / name
        print(f"GET {url}")
        urllib.request.urlretrieve(url, dest)
    for name, body in SVG_CUSTOM.items():
        (OUT / name).write_text(body, encoding="utf-8")
        print(f"Wrote {name}")
    print(f"Done -> {OUT}")


if __name__ == "__main__":
    main()