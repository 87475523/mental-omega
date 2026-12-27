#!/usr/bin/env python3
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "mo3logo.png"
ICO = ROOT / "assets" / "img" / "favicon.ico"
ctx = ssl.create_default_context()
for url, dest in (
    ("https://mentalomega.com/images/mo3logo.png", OUT),
    ("https://mentalomega.com/favicon.ico", ICO),
):
    req = urllib.request.Request(url, headers={"User-Agent": "MentalOmegaCodex/1.0"})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as resp:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(resp.read())
    print("Wrote", dest, dest.stat().st_size, "bytes")