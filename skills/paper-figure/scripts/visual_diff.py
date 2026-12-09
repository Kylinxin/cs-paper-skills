#!/usr/bin/env python3
"""L2 Visual Diff & 1:1 Alignment Inspector for reference-vs-rendered comparison.

Produces three inspection artifacts for Visual QA (`read_file`):
1. `compare_side_by_side.png` — Reference vs Rendered side-by-side (or stacked if wide).
2. `compare_overlay_50.png`   — 50% alpha overlay (reference tinted cyan, rendered tinted magenta
                                 on non-white strokes/shapes) so 2px spatial drift pops immediately.
3. `compare_diff_heat.png`    — Per-pixel L1 residual heatmap highlighting color/stroke mismatches.

Also prints quantitative metrics (global MAE, edge correlation, worst 4x4 grid cells).

Usage:
    python visual_diff.py --ref ref.png --rendered rendered.png --out-dir ./diff_out
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _load_rgb(path: Path) -> Image.Image:
    img = Image.open(path)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        bg.paste(img.convert("RGBA"), (0, 0), img.convert("RGBA"))
        return bg.convert("RGB")
    return img.convert("RGB")


def _gradient_mag(gray: np.ndarray) -> np.ndarray:
    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:, :1]))
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1, :]))
    return np.hypot(gx, gy)


def make_side_by_side(ref: Image.Image, ren: Image.Image) -> Image.Image:
    w, h = ref.size
    header_h = 36
    gap = 12
    stack_vertical = (w / max(h, 1)) >= 1.35

    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
    except Exception:
        font = ImageFont.load_default()

    if stack_vertical:
        out = Image.new("RGB", (w, header_h * 2 + h * 2 + gap), (245, 247, 250))
        draw = ImageDraw.Draw(out)
        draw.text((12, 8), "REFERENCE (Original)", fill=(15, 23, 42), font=font)
        out.paste(ref, (0, header_h))
        y2 = header_h + h + gap
        draw.text((12, y2 + 8), "RENDERED (Vector -> Illustrator 2025)", fill=(15, 23, 42), font=font)
        out.paste(ren, (0, y2 + header_h))
    else:
        out = Image.new("RGB", (w * 2 + gap, header_h + h), (245, 247, 250))
        draw = ImageDraw.Draw(out)
        draw.text((12, 8), "REFERENCE (Original)", fill=(15, 23, 42), font=font)
        draw.text((w + gap + 12, 8), "RENDERED (Vector -> Illustrator 2025)", fill=(15, 23, 42), font=font)
        out.paste(ref, (0, header_h))
        out.paste(ren, (w + gap, header_h))
    return out


def make_overlay(ref_arr: np.ndarray, ren_arr: np.ndarray) -> Image.Image:
    """Anaglyph-like structural overlay:
    - Reference ink mapped into Cyan channel
    - Rendered ink mapped into Magenta channel
    - Exact overlap turns dark neutral gray/black; misalignment shows clear cyan/magenta fringe.
    """
    ref_gray = ref_arr.mean(axis=2) / 255.0
    ren_gray = ren_arr.mean(axis=2) / 255.0
    # Soft 50% natural blend + subtle structural tint
    r = np.clip(0.5 * ref_arr[:, :, 0] + 0.5 * ren_arr[:, :, 0] - 55.0 * np.maximum(0.0, ren_gray - ref_gray), 0, 255)
    g = np.clip(0.5 * ref_arr[:, :, 1] + 0.5 * ren_arr[:, :, 1] - 55.0 * np.abs(ref_gray - ren_gray), 0, 255)
    b = np.clip(0.5 * ref_arr[:, :, 2] + 0.5 * ren_arr[:, :, 2] - 55.0 * np.maximum(0.0, ref_gray - ren_gray), 0, 255)
    return Image.fromarray(np.stack([r, g, b], axis=2).astype(np.uint8), mode="RGB")


def make_diff_heatmap(ref_arr: np.ndarray, ren_arr: np.ndarray) -> Image.Image:
    diff = np.abs(ref_arr - ren_arr).mean(axis=2)  # 0..255
    norm = np.clip(diff / 80.0, 0.0, 1.0)
    # White -> Amber -> Crimson heatmap
    r = np.clip(255.0 - 35.0 * norm, 0, 255)
    g = np.clip(255.0 * (1.0 - 0.85 * norm), 0, 255)
    b = np.clip(255.0 * (1.0 - 0.95 * norm), 0, 255)
    return Image.fromarray(np.stack([r, g, b], axis=2).astype(np.uint8), mode="RGB")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 1:1 visual diff artifacts between reference and rendered figure.")
    parser.add_argument("--ref", required=True, help="Reference PNG/JPG path")
    parser.add_argument("--rendered", required=True, help="Rendered PNG path from Illustrator or Matplotlib")
    parser.add_argument("--out-dir", required=True, help="Output directory for comparison PNGs and JSON report")
    parser.add_argument("--max-width", type=int, default=1800, help="Cap comparison width in px")
    args = parser.parse_args()

    ref_img = _load_rgb(Path(args.ref).expanduser().resolve())
    ren_img = _load_rgb(Path(args.rendered).expanduser().resolve())

    # Align both to common size (reference aspect ratio, capped at max_width)
    tw, th = ref_img.size
    if tw > args.max_width:
        scale = args.max_width / tw
        tw, th = args.max_width, max(1, int(round(th * scale)))
        ref_img = ref_img.resize((tw, th), Image.Resampling.LANCZOS)
    if ren_img.size != (tw, th):
        ren_img = ren_img.resize((tw, th), Image.Resampling.LANCZOS)

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    ref_arr = np.asarray(ref_img, dtype=np.float32)
    ren_arr = np.asarray(ren_img, dtype=np.float32)

    sbs = make_side_by_side(ref_img, ren_img)
    ovl = make_overlay(ref_arr, ren_arr)
    heat = make_diff_heatmap(ref_arr, ren_arr)

    p_sbs = out_dir / "compare_side_by_side.png"
    p_ovl = out_dir / "compare_overlay_50.png"
    p_heat = out_dir / "compare_diff_heat.png"
    sbs.save(p_sbs)
    ovl.save(p_ovl)
    heat.save(p_heat)

    mae = float(np.abs(ref_arr - ren_arr).mean())
    e_ref = _gradient_mag(ref_arr.mean(axis=2))
    e_ren = _gradient_mag(ren_arr.mean(axis=2))
    denom = float(np.linalg.norm(e_ref) * np.linalg.norm(e_ren)) + 1e-8
    edge_cos = float(np.sum(e_ref * e_ren) / denom)

    # 4x4 grid hotspot ranking
    cell_diff = np.abs(ref_arr - ren_arr).mean(axis=2)
    hotspots = []
    for r in range(4):
        for c in range(4):
            y0, y1 = int(r * th / 4), int((r + 1) * th / 4)
            x0, x1 = int(c * tw / 4), int((c + 1) * tw / 4)
            score = float(cell_diff[y0:y1, x0:x1].mean())
            hotspots.append(
                {
                    "cell": f"row{r}_col{c}",
                    "pct_box": [c * 25, r * 25, (c + 1) * 25, (r + 1) * 25],
                    "mae": round(score, 2),
                }
            )
    hotspots.sort(key=lambda d: d["mae"], reverse=True)

    report = {
        "aligned_size_px": [tw, th],
        "global_mae_0_255": round(mae, 2),
        "edge_cosine_similarity": round(edge_cos, 4),
        "top_diff_hotspots": hotspots[:4],
        "outputs": {
            "side_by_side": str(p_sbs),
            "overlay_50": str(p_ovl),
            "diff_heat": str(p_heat),
        },
    }
    (out_dir / "diff_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
