#!/usr/bin/env python3
"""Reference figure reverse-engineering probe (for 1:1 vector replication).

Given a reference PNG/JPG/PDF figure:
1. Renders a dual-ruler coordinate grid overlay (percent + pixel ticks) so layout
   coordinates [x, y, w, h] are measured rather than guessed.
2. Extracts dominant non-white palette colors (exact HEX) via quantized sampling.
3. Optionally samples exact median RGB/HEX at user-specified (x, y) coordinates
   (pixels or normalized [0, 1] fractions).

Usage:
    python ref_probe.py --input ref.png --out-dir ./probe_out
    python ref_probe.py --input ref.png --out-dir ./probe_out --sample "bg:0.1,0.2" "card:0.5,0.5"
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load_reference_image(path: Path, pdf_dpi: int = 300) -> Image.Image:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / "page"
            subprocess.run(
                ["pdftoppm", "-png", "-r", str(pdf_dpi), "-f", "1", "-l", "1", str(path), str(prefix)],
                check=True,
                capture_output=True,
            )
            pngs = sorted(Path(tmp).glob("page*.png"))
            if not pngs:
                raise RuntimeError(f"pdftoppm produced no PNG for {path}")
            return Image.open(pngs[0]).convert("RGB")
    img = Image.open(path)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        rgba = img.convert("RGBA")
        bg.paste(rgba, (0, 0), rgba)
        return bg.convert("RGB")
    return img.convert("RGB")


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def draw_grid_overlay(img: Image.Image, step_pct: int = 5) -> Image.Image:
    # Cap preview image width to 2400px so ruler fonts and lines remain crisp
    work = img.copy()
    orig_w, orig_h = img.size
    if orig_w > 2400:
        scale = 2400.0 / orig_w
        work = img.resize((2400, max(1, int(round(orig_h * scale)))), Image.Resampling.LANCZOS)
    w, h = work.size
    margin_left = 72
    margin_top = 56
    margin_right = 32
    margin_bottom = 16
    canvas = Image.new("RGB", (w + margin_left + margin_right, h + margin_top + margin_bottom), (250, 250, 250))
    canvas.paste(work, (margin_left, margin_top))

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
        font_sm = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
    except Exception:
        font = ImageFont.load_default()
        font_sm = font

    # Border around reference image
    draw.rectangle(
        [margin_left, margin_top, margin_left + w - 1, margin_top + h - 1],
        outline=(220, 38, 38, 220),
        width=2,
    )

    for pct in range(0, 101, step_pct):
        is_major = pct % 10 == 0
        color = (220, 38, 38, 125) if is_major else (59, 130, 246, 75)
        lw = 1 if not is_major else 2

        # Vertical grid line
        x = margin_left + int(round(w * pct / 100.0))
        draw.line([(x, margin_top), (x, margin_top + h)], fill=color, width=lw)
        if is_major:
            px_x = int(round(w * pct / 100.0))
            draw.text((x - 16, 6), f"{pct}%", fill=(185, 28, 28, 255), font=font)
            draw.text((x - 18, 26), f"{px_x}px", fill=(71, 85, 105, 255), font=font_sm)

        # Horizontal grid line
        y = margin_top + int(round(h * pct / 100.0))
        draw.line([(margin_left, y), (margin_left + w, y)], fill=color, width=lw)
        if is_major:
            px_y = int(round(h * pct / 100.0))
            draw.text((6, y - 12), f"{pct}%", fill=(185, 28, 28, 255), font=font)
            draw.text((6, y + 3), f"{px_y}", fill=(71, 85, 105, 255), font=font_sm)

    combined = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    return combined


def extract_dominant_palette(img: Image.Image, top_k: int = 16, bin_size: int = 8) -> List[Dict]:
    # Downsample slightly for fast palette clustering while keeping exact colors
    small = img.copy()
    small.thumbnail((900, 900), Image.Resampling.NEAREST)
    arr = np.asarray(small, dtype=np.int32).reshape(-1, 3)

    # Quantize to buckets and recover true median RGB per bucket
    q = (arr // bin_size) * bin_size
    keys = [tuple(row) for row in q]
    counts = Counter(keys)

    # Build index for median recovery
    bucket_pixels: Dict[Tuple[int, int, int], List[np.ndarray]] = {}
    top_buckets = [k for k, _ in counts.most_common(top_k * 4)]
    top_set = set(top_buckets)
    for row, key in zip(arr, keys):
        if key in top_set:
            bucket_pixels.setdefault(key, []).append(row)

    results: List[Dict] = []
    total = len(arr)
    for key, cnt in counts.most_common(top_k * 4):
        pts = np.asarray(bucket_pixels[key], dtype=np.int32)
        med = tuple(int(v) for v in np.median(pts, axis=0))
        # Deduplicate near-identical colors (L1 < 18)
        if any(sum(abs(med[c] - prev["rgb"][c]) for c in range(3)) < 18 for prev in results):
            continue
        results.append(
            {
                "hex": rgb_to_hex(med),
                "rgb": list(med),
                "share_pct": round(100.0 * cnt / total, 2),
            }
        )
        if len(results) >= top_k:
            break
    return results


def sample_points(img: Image.Image, specs: List[str], radius: int = 2) -> Dict[str, Dict]:
    arr = np.asarray(img, dtype=np.int32)
    h, w, _ = arr.shape
    sampled: Dict[str, Dict] = {}
    for spec in specs:
        if ":" in spec:
            name, coords = spec.split(":", 1)
        else:
            name, coords = spec, spec
        xs, ys = coords.split(",")
        xv, yv = float(xs.strip()), float(ys.strip())
        px = int(round(xv * (w - 1))) if 0.0 <= xv <= 1.0 else int(round(xv))
        py = int(round(yv * (h - 1))) if 0.0 <= yv <= 1.0 else int(round(yv))
        px = max(0, min(w - 1, px))
        py = max(0, min(h - 1, py))
        patch = arr[max(0, py - radius) : min(h, py + radius + 1), max(0, px - radius) : min(w, px + radius + 1)]
        med = tuple(int(v) for v in np.median(patch.reshape(-1, 3), axis=0))
        sampled[name.strip()] = {
            "px": [px, py],
            "pct": [round(100.0 * px / w, 2), round(100.0 * py / h, 2)],
            "rgb": list(med),
            "hex": rgb_to_hex(med),
        }
    return sampled


def main() -> None:
    parser = argparse.ArgumentParser(description="Probe reference figure geometry and colors for 1:1 replication.")
    parser.add_argument("--input", required=True, help="Path to reference PNG/JPG/PDF")
    parser.add_argument("--out-dir", required=True, help="Output directory for grid image and palette JSON")
    parser.add_argument("--step-pct", type=int, default=5, help="Grid line interval in percent (default: 5)")
    parser.add_argument("--top-k", type=int, default=16, help="Number of dominant colors to extract")
    parser.add_argument(
        "--sample",
        nargs="*",
        default=[],
        help="Optional point color probes as 'name:x,y' (0..1 fraction or integer pixel)",
    )
    args = parser.parse_args()

    in_path = Path(args.input).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    img = load_reference_image(in_path)
    w, h = img.size

    grid_img = draw_grid_overlay(img, step_pct=args.step_pct)
    grid_path = out_dir / "ref_grid.png"
    grid_img.save(grid_path)

    palette = extract_dominant_palette(img, top_k=args.top_k)
    samples = sample_points(img, args.sample) if args.sample else {}

    meta = {
        "input": str(in_path),
        "width_px": w,
        "height_px": h,
        "aspect_ratio": round(w / h, 4),
        "recommended_pt_ieee_double": [516.0, round(516.0 * h / w, 2)],
        "recommended_pt_ieee_single": [252.0, round(252.0 * h / w, 2)],
        "grid_image": str(grid_path),
        "dominant_palette": palette,
        "sampled_points": samples,
    }
    meta_path = out_dir / "palette.json"
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
