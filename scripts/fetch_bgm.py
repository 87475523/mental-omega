#!/usr/bin/env python3
"""从 B 站官方 MV 下载背景音乐到 assets/audio/（需已安装 yt-dlp）。"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "audio"
URL = "https://www.bilibili.com/video/BV1c2421c76Y/"
OUT_TEMPLATE = str(OUT_DIR / "the-last-line-of-defence.%(ext)s")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        "yt-dlp",
        "--no-playlist",
        "-f",
        "bestaudio",
        "--extract-audio",
        "--audio-format",
        "mp3",
        "--audio-quality",
        "0",
        "-o",
        OUT_TEMPLATE,
        URL,
    ]
    print("Running:", " ".join(cmd))
    subprocess.check_call(cmd)
    print("Saved to", OUT_DIR / "the-last-line-of-defence.mp3")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        print("请先安装 yt-dlp：pip install yt-dlp", file=sys.stderr)
        sys.exit(1)