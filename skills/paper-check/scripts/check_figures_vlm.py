#!/usr/bin/env python3
"""
Publication Figure Quality Checker & VLM Preview Renderer (IEEE / ACM / NeurIPS).

Checks:
1. Missing figure files referenced by \\includegraphics.
2. Vector format preference (PDF/EPS over raster PNG/JPG) & raster DPI threshold.
3. PDF canvas shrink-ratio check against target venue column width (IEEE: 3.5 / 7.16 in;
   ACM: 3.33 / 7.0 in; NeurIPS: 5.5 in).
4. Optional --render-preview <dir> to render 200 DPI PNGs via PyMuPDF (fitz) or pdftoppm
   for multimodal VLM inspection.

Usage:
    python3 check_figures_vlm.py main.tex --venue ieee --render-preview /tmp/fig_preview
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    from PIL import Image
except ImportError:
    Image = None

VENUE_WIDTHS_IN = {
    "ieee": (3.5, 7.16),
    "acm": (3.33, 7.0),
    "neurips": (5.5, 5.5),
}


def parse_graphics_paths(content: str, root: Path) -> list[Path]:
    paths = [root]
    m = re.search(r"\\graphicspath\s*\{((?:\s*\{[^{}]*\}\s*)+)\}", content, re.DOTALL)
    if m:
        for p in re.findall(r"\{([^{}]*)\}", m.group(1)):
            cand = (root / p.strip()).resolve()
            if cand.exists() and cand.is_relative_to(root.resolve()):
                paths.append(cand)
    return paths


def resolve_figure(rel: str, search_paths: list[Path], root: Path) -> Optional[Path]:
    for base in search_paths:
        for ext in ("", ".pdf", ".eps", ".png", ".jpg", ".jpeg"):
            cand = base / (rel + ext)
            if cand.exists() and cand.resolve().is_relative_to(root.resolve()):
                return cand.resolve()
    return None


def render_pdf_png(pdf_path: Path, out_dir: Path, idx: int, dpi: int) -> Optional[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_png = out_dir / f"fig_{idx:02d}_{pdf_path.stem}.png"
    if fitz is not None:
        try:
            doc = fitz.open(str(pdf_path))
            if len(doc) > 0:
                doc[0].get_pixmap(dpi=dpi).save(str(out_png))
                doc.close()
                return out_png
            doc.close()
        except Exception:
            pass
    pdftoppm = shutil.which("pdftoppm")
    if pdftoppm:
        prefix = out_dir / f"fig_{idx:02d}_{pdf_path.stem}"
        r = subprocess.run([pdftoppm, "-png", "-r", str(dpi), "-f", "1", "-l", "1", "-singlefile", str(pdf_path), str(prefix)], capture_output=True)
        if r.returncode == 0 and out_png.exists():
            return out_png
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check LaTeX figure geometry & render PNG previews for VLM QA")
    parser.add_argument("file", type=Path, help="Main LaTeX file")
    parser.add_argument("--venue", choices=list(VENUE_WIDTHS_IN), default="ieee", help="Target venue column widths")
    parser.add_argument("--min-dpi", type=int, default=300, help="Minimum DPI for raster images")
    parser.add_argument("--render-preview", type=Path, default=None, help="Directory to export 200 DPI PNG previews")
    parser.add_argument("--preview-dpi", type=int, default=200, help="DPI for rendered PNG previews")
    args = parser.parse_args()

    if not args.file.exists():
        print(f"[ERROR] File not found: {args.file}", file=sys.stderr)
        return 1

    root = args.file.parent
    content = args.file.read_text(encoding="utf-8", errors="ignore")
    search_paths = parse_graphics_paths(content, root)
    single_w, double_w = VENUE_WIDTHS_IN[args.venue]

    in_starred = False
    issues_total = 0
    previews: list[tuple[str, Path]] = []
    fig_idx = 0

    print(f"Figure Check: {args.file} (venue={args.venue}, col={single_w}/{double_w} in)")
    print("-" * 68)

    for lineno, raw in enumerate(content.splitlines(), 1):
        line = re.sub(r"(?<!\\)%.*$", "", raw).strip()
        if r"\begin{figure*}" in line:
            in_starred = True
        elif r"\end{figure*}" in line:
            in_starred = False
        for m in re.finditer(r"\\includegraphics(?:\[([^\]]*)\])?\{([^}]+)\}", line):
            fig_idx += 1
            opts, rel = (m.group(1) or ""), m.group(2).strip()
            abs_p = resolve_figure(rel, search_paths, root)
            if not abs_p:
                print(f"[ERROR] Line {lineno}: missing figure '{rel}'")
                issues_total += 1
                continue

            span = "double" if (in_starred or "\\textwidth" in opts) else "single"
            target_w = double_w if span == "double" else single_w
            ext = abs_p.suffix.lower()
            fig_issues: list[str] = []
            meta = ""

            if ext == ".pdf" and fitz is not None:
                doc = fitz.open(str(abs_p))
                if len(doc) > 0:
                    w_in, h_in = doc[0].rect.width / 72.0, doc[0].rect.height / 72.0
                    scale = target_w / max(w_in, 0.01)
                    meta = f" [{span}-col | {w_in:.2f}x{h_in:.2f}in | scale={scale:.2f}x]"
                    if scale < 0.45:
                        fig_issues.append(f"Heavy shrink ({scale:.2f}x into {target_w}in); labels risk dropping below 7pt.")
                    if len(doc) > 1:
                        fig_issues.append(f"Multi-page PDF ({len(doc)} pages).")
                doc.close()
            elif ext in (".png", ".jpg", ".jpeg", ".bmp"):
                fig_issues.append(f"Raster format ({ext}); prefer vector PDF/EPS.")
                if Image is not None:
                    with Image.open(abs_p) as img:
                        dpi = img.info.get("dpi")
                        if dpi and (dpi[0] < args.min_dpi or dpi[1] < args.min_dpi):
                            fig_issues.append(f"Low DPI: {int(dpi[0])}x{int(dpi[1])} < {args.min_dpi}")

            if args.render_preview is not None:
                if ext == ".pdf":
                    png = render_pdf_png(abs_p, args.render_preview, fig_idx, args.preview_dpi)
                    if png:
                        previews.append((rel, png))
                elif ext in (".png", ".jpg", ".jpeg"):
                    previews.append((rel, abs_p))

            if fig_issues:
                print(f"[WARN]  Line {lineno}: {rel}{meta}")
                for msg in fig_issues:
                    print(f"        - {msg}")
                issues_total += 1
            else:
                print(f"[OK]    Line {lineno}: {rel}{meta}")

    if previews:
        print("-" * 68)
        print("VLM VISUAL QA PREVIEW MANIFEST (inspect each PNG with your agent's image reader):")
        for rel, png in previews:
            print(f"  - {rel} -> {png}")
    print("-" * 68)
    if fig_idx == 0:
        print("[INFO] No \\includegraphics statements found.")
        return 0
    return 1 if issues_total > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
