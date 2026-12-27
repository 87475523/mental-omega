#!/usr/bin/env python3
"""从 B 站截图裁剪心灵终结子阵营旗，抠图并增强画质，输出 PNG（含 alpha）。"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "flags"
SOURCE = OUT / "source"
PREVIEW = OUT / "_preview"
OUT.mkdir(parents=True, exist_ok=True)
SOURCE.mkdir(parents=True, exist_ok=True)

# 时间戳 → 输出文件；kind=overlay（顶栏旗+字幕）或 crop（仅矩形旗面区域）
JOBS: list[tuple[str, str, dict[str, Any]]] = [
    ("13-55-41", "usa.png", {"kind": "crop", "box": (0.08, 0.02, 0.92, 0.34)}),
    ("13-55-52", "pacific.png", {"kind": "crop", "box": (0.27, 0.05, 0.73, 0.47)}),
    ("13-56-04", "europe.png", {"kind": "overlay"}),
    ("13-56-48", "latin.png", {"kind": "crop", "box": (0.30, 0.14, 0.78, 0.68)}),
    ("13-57-02", "china.png", {"kind": "crop", "box": (0.14, 0.10, 0.92, 0.66)}),
    ("13-57-20", "russia.png", {"kind": "crop", "box": (0.39, 0.12, 0.73, 0.57), "solid": True}),
    ("13-57-37", "psicorp.png", {"kind": "crop", "box": (0.24, 0.05, 0.76, 0.34)}),
    ("13-57-50", "scorpion.png", {"kind": "crop", "box": (0.20, 0.05, 0.80, 0.50)}),
    ("13-58-01", "hqguard.png", {"kind": "crop", "box": (0.24, 0.05, 0.76, 0.34)}),
    ("13-58-14", "bastion.png", {"kind": "crop", "box": (0.32, 0.12, 0.78, 0.52)}),
    ("13-58-22", "wings.png", {"kind": "crop", "box": (0.33, 0.04, 0.69, 0.34)}),
    ("13-58-30", "haihead.png", {"kind": "crop", "box": (0.20, 0.05, 0.80, 0.46)}),
]

TARGET_W = 640
TARGET_H = 400


def find_screenshot(token: str) -> Path:
    for p in ROOT.glob("Screenshot*.png"):
        if token in p.name:
            return p
    raise FileNotFoundError(token)


def detect_overlay_label_row(rgb: np.ndarray) -> int:
    """B 站叠加层：字幕条（白字+蓝底）紧挨旗面下方。"""
    h, w = rgb.shape[:2]
    x0, x1 = w // 5, 4 * w // 5
    streak = 0
    for y in range(48, int(h * 0.72)):
        row = rgb[y, x0:x1]
        bright = np.mean(row.mean(axis=1) > 212)
        sat = np.mean(row.max(axis=1) - row.min(axis=1))
        blue = np.mean((row[:, 2] > row[:, 0] + 12) & (row[:, 2] > 95))
        if bright > 0.78 and sat < 52 and blue > 0.82:
            streak += 1
            if streak >= 2:
                return y - 1
        else:
            streak = 0
    return int(h * 0.38)


def sample_background_overlay(rgb: np.ndarray) -> np.ndarray:
    h, w = rgb.shape[:2]
    band = max(6, h // 28)
    side = max(8, w // 32)
    strips = (
        rgb[:band, :side],
        rgb[:band, -side:],
        rgb[h // 4 : h // 4 + band, :side],
        rgb[h // 4 : h // 4 + band, -side:],
    )
    pts: list[np.ndarray] = []
    for block in strips:
        pts.extend(block.reshape(-1, 3))
    return np.median(np.array(pts), axis=0)


def sample_background(rgb: np.ndarray) -> np.ndarray:
    h, w = rgb.shape[:2]
    pad = max(4, min(h, w) // 24)
    pts: list[np.ndarray] = []
    corners = (
        rgb[:pad, :pad],
        rgb[:pad, -pad:],
        rgb[-pad:, :pad],
        rgb[-pad:, -pad:],
    )
    for block in corners:
        flat = block.reshape(-1, 3)
        sat = flat.max(axis=1) - flat.min(axis=1)
        for i in np.where(sat < 70)[0]:
            pts.append(flat[i])
    if len(pts) < 12:
        for x in range(0, w, max(2, w // 12)):
            pts.append(rgb[1, x])
    return np.median(np.array(pts), axis=0)


def alpha_from_background(
    rgb: np.ndarray,
    *,
    thresh: float = 28.0,
    soft: float = 20.0,
    white_key: bool = False,
) -> np.ndarray:
    bg = sample_background(rgb)
    dist = np.linalg.norm(rgb.astype(np.float32) - bg, axis=2)
    sat = rgb.max(axis=2).astype(np.float32) - rgb.min(axis=2).astype(np.float32)
    fg = np.maximum(dist, np.maximum(0.0, sat - 22.0) * 1.1)
    alpha = np.clip((fg - thresh) / soft * 255.0, 0, 255).astype(np.uint8)

    if white_key:
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        near_white = (r >= 232) & (g >= 232) & (b >= 232)
        bg_like = dist < 38
        fade = (np.minimum(np.minimum(r, g), b).astype(np.int16) - 210).clip(0, 45)
        edge_a = (255 - fade.astype(np.uint8) * 6).astype(np.uint8)
        alpha = np.where(near_white & bg_like, np.minimum(alpha, edge_a), alpha)

    return alpha


def refine_alpha(alpha: np.ndarray) -> np.ndarray:
    im = Image.fromarray(alpha, mode="L")
    im = im.filter(ImageFilter.MaxFilter(3))
    im = im.filter(ImageFilter.MinFilter(3))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    return np.array(im)


def tight_bbox(alpha: np.ndarray, min_alpha: int = 72) -> tuple[int, int, int, int] | None:
    occ_row = (alpha >= min_alpha).mean(axis=1)
    occ_col = (alpha >= min_alpha).mean(axis=0)
    ys = np.where(occ_row >= 0.06)[0]
    xs = np.where(occ_col >= 0.06)[0]
    if len(xs) == 0 or len(ys) == 0:
        ys, xs = np.where(alpha >= min_alpha)
        if len(xs) == 0:
            return None
        return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def norm_crop(rgb: np.ndarray, box: tuple[float, float, float, float]) -> np.ndarray:
    h, w = rgb.shape[:2]
    x0, y0, x1, y1 = box
    return rgb[
        int(h * y0) : int(h * y1),
        int(w * x0) : int(w * x1),
    ]


def to_rgba(rgb: np.ndarray, alpha: np.ndarray) -> Image.Image:
    rgba = np.dstack([rgb, alpha])
    return Image.fromarray(rgba, mode="RGBA")


def pad_to_canvas(im: Image.Image, tw: int, th: int) -> Image.Image:
    w, h = im.size
    scale = min(tw / w, th / h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ox, oy = (tw - nw) // 2, (th - nh) // 2
    canvas.paste(im, (ox, oy), im)
    return canvas


def enhance(im: Image.Image) -> Image.Image:
    im = ImageEnhance.Contrast(im).enhance(1.1)
    im = ImageEnhance.Color(im).enhance(1.15)
    im = ImageEnhance.Sharpness(im).enhance(1.45)
    rgb = im.convert("RGB")
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.4, percent=100, threshold=2))
    if im.mode == "RGBA":
        a = im.split()[3]
        return Image.merge("RGBA", (*rgb.split(), a))
    return rgb.convert("RGBA")


def extract_flag(path: Path, opts: dict[str, Any]) -> Image.Image:
    rgb = np.array(Image.open(path).convert("RGB"))
    white_key = bool(opts.get("white_key"))

    overlay = opts.get("kind") == "overlay"
    if overlay:
        label_y = detect_overlay_label_row(rgb)
        work = rgb[:label_y]
        thresh, soft = 24.0, 17.0
        bg_sampler = sample_background_overlay
    else:
        work = norm_crop(rgb, opts["box"])  # type: ignore[arg-type]
        thresh, soft = 22.0, 16.0
        bg_sampler = sample_background

    def _alpha_fn(img: np.ndarray) -> np.ndarray:
        bg = bg_sampler(img)
        dist = np.linalg.norm(img.astype(np.float32) - bg, axis=2)
        sat = img.max(axis=2).astype(np.float32) - img.min(axis=2).astype(np.float32)
        fg = np.maximum(dist, np.maximum(0.0, sat - 22.0) * 1.1)
        a = np.clip((fg - thresh) / soft * 255.0, 0, 255).astype(np.uint8)
        return a, bg

    if opts.get("solid"):
        alpha = np.full(work.shape[:2], 255, dtype=np.uint8)
        bg = sample_background(work)
    else:
        alpha, bg = _alpha_fn(work)
        if white_key:
            dist = np.linalg.norm(work.astype(np.float32) - bg, axis=2)
            r, g, b = work[:, :, 0], work[:, :, 1], work[:, :, 2]
            near_white = (r >= 232) & (g >= 232) & (b >= 232)
            bg_like = dist < 38
            fade = (np.minimum(np.minimum(r, g), b).astype(np.int16) - 210).clip(0, 45)
            edge_a = (255 - fade.astype(np.uint8) * 6).astype(np.uint8)
            alpha = np.where(near_white & bg_like, np.minimum(alpha, edge_a), alpha).astype(
                np.uint8
            )
        if overlay:
            dist = np.linalg.norm(work.astype(np.float32) - bg, axis=2)
            alpha = np.where(dist < 18, 0, alpha).astype(np.uint8)
    alpha = refine_alpha(alpha)
    bb = tight_bbox(alpha)
    if bb:
        x0, y0, x1, y1 = bb
        work = work[y0:y1, x0:x1]
        alpha = alpha[y0:y1, x0:x1]

    flag = to_rgba(work, alpha)
    flag = pad_to_canvas(flag, TARGET_W, TARGET_H)
    return enhance(flag)


def main() -> None:
    import shutil

    PREVIEW.mkdir(exist_ok=True)
    for token, out_name, opts in JOBS:
        src = find_screenshot(token)
        dest_src = SOURCE / src.name
        if not dest_src.exists():
            shutil.copy2(src, dest_src)
        flag = extract_flag(src, opts)
        out_path = OUT / out_name.replace(".png", ".png")
        flag.save(out_path, optimize=True)
        flag.save(PREVIEW / out_name, optimize=True)
        print(f"{token} -> {out_path} ({flag.size}, alpha)")

    usa = Image.open(OUT / "usa.png").convert("RGBA")
    eu = Image.open(OUT / "europe.png").convert("RGBA")
    combo = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    combo.paste(usa.crop((0, 0, TARGET_W // 2, TARGET_H)), (0, 0), usa.crop((0, 0, TARGET_W // 2, TARGET_H)))
    combo.paste(
        eu.crop((TARGET_W // 2, 0, TARGET_W, TARGET_H)),
        (TARGET_W // 2, 0),
        eu.crop((TARGET_W // 2, 0, TARGET_W, TARGET_H)),
    )
    combo.save(OUT / "coalition.png", optimize=True)
    print("coalition.png (usa|europe composite)")

    for src_name, dst in [
        ("usa.png", "allied.png"),
        ("russia.png", "soviet.png"),
        ("psicorp.png", "epsilon.png"),
        ("haihead.png", "foehn.png"),
    ]:
        Image.open(OUT / src_name).save(OUT / dst)

    neutral = Image.new("RGBA", (TARGET_W, TARGET_H), (48, 52, 64, 255))
    from PIL import ImageDraw

    draw = ImageDraw.Draw(neutral)
    draw.rectangle((40, 40, TARGET_W - 40, TARGET_H - 40), outline=(120, 130, 150, 255), width=4)
    neutral.save(OUT / "neutral.png")
    print("neutral.png")


if __name__ == "__main__":
    main()