#!/usr/bin/env python3
"""Minimal, zero-leak 5-layer SVG starter template for `paper-figure`.

Demonstrates the exact 5-layer Adobe Illustrator contract:
  - Integer artboard (664 x 360 pt) with 0.05pt-inset invisible anchor rect in every layer
  - Single installed font-family per <text> (Times New Roman / Helvetica)
  - Explicit baseline calculation (by = yc + 0.34 * size; zero dominant-baseline="central")
  - Explicit <polygon> arrowheads (zero SVG <marker>)
  - Pure-vector icons and container IDs (`data-parent`) for `svg_lint.py`

Usage:
    python3 build_demo_architecture.py --out-dir /tmp/pf_demo
    python3 ../scripts/svg_lint.py --svg /tmp/pf_demo/demo_architecture_combined.svg
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import List
from xml.sax.saxutils import escape as xml_escape

W, H = 664, 360


def anchor_rect() -> str:
    return f'<rect x="0.05" y="0.05" width="{W - 0.1:.2f}" height="{H - 0.1:.2f}" fill="none" stroke="none"/>'


def wrap_svg(body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">\n'
        f"{anchor_rect()}\n{body}\n</svg>\n"
    )


def arrow_head(x: float, y: float, angle_deg: float, color: str = "#111111", length: float = 5.6, half_w: float = 2.7) -> str:
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    bx, by = x - length * ca, y - length * sa
    p1x, p1y = bx - half_w * sa, by + half_w * ca
    p2x, p2y = bx + half_w * sa, by - half_w * ca
    return f'<polygon points="{x:.2f},{y:.2f} {p1x:.2f},{p1y:.2f} {p2x:.2f},{p2y:.2f}" fill="{color}" stroke="none"/>'


def line_arrow(x1: float, y1: float, x2: float, y2: float, color: str = "#111111", sw: float = 1.5, hl: float = 5.6) -> str:
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    rad = math.radians(ang)
    ex, ey = x2 - (hl * 0.72) * math.cos(rad), y2 - (hl * 0.72) * math.sin(rad)
    return (
        f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{ex:.2f}" y2="{ey:.2f}" stroke="{color}" stroke-width="{sw:.2f}"/>\n'
        + arrow_head(x2, y2, ang, color=color, length=hl, half_w=hl * 0.48)
    )


def text_el(
    x: float,
    yc: float,
    txt: str,
    size: float = 11.5,
    anchor: str = "middle",
    color: str = "#111111",
    weight: str = "normal",
    style: str = "normal",
    family: str = "Times New Roman",
    parent: str = "",
) -> str:
    by = yc + 0.34 * size
    dp = f' data-parent="{parent}"' if parent else ""
    return (
        f'<text x="{x:.2f}" y="{by:.2f}" font-family="{family}" font-size="{size:.2f}" '
        f'font-weight="{weight}" font-style="{style}" fill="{color}" text-anchor="{anchor}"{dp}>'
        f"{xml_escape(txt)}</text>"
    )


def draw_ribbon_badge(x: float, y: float, fill: str, stroke: str) -> str:
    outer = f"M {x+5:.1f},{y-2:.1f} L {x+23:.1f},{y-2:.1f} L {x+31:.1f},{y+14:.1f} L {x+23:.1f},{y+30:.1f} L {x+5:.1f},{y+30:.1f} Z"
    inner = (
        f"M {x:.1f},{y+2:.1f} Q {x:.1f},{y:.1f} {x+2:.1f},{y:.1f} L {x+20:.1f},{y:.1f} "
        f"L {x+27:.1f},{y+14:.1f} L {x+20:.1f},{y+28:.1f} L {x+2:.1f},{y+28:.1f} Q {x:.1f},{y+28:.1f} {x:.1f},{y+26:.1f} Z"
    )
    return (
        f'<path d="{outer}" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.0"/>\n'
        f'<path d="{inner}" fill="{fill}" stroke="none"/>'
    )


def draw_database(cx: float, cy: float, w: float = 34.0, h: float = 34.0) -> str:
    rx, ry = w / 2.0, 5.2
    top, bot = cy - h / 2.0 + ry, cy + h / 2.0 - ry
    mid1, mid2 = top + (bot - top) * 0.34, top + (bot - top) * 0.67
    x0, x1 = cx - rx, cx + rx
    return "\n".join([
        f'<path d="M {x0:.1f},{top:.1f} L {x0:.1f},{bot:.1f} A {rx:.1f},{ry:.1f} 0 0 0 {x1:.1f},{bot:.1f} L {x1:.1f},{top:.1f} Z" fill="#FFFFFF" stroke="#111111" stroke-width="1.7"/>',
        f'<ellipse cx="{cx:.1f}" cy="{top:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#FFFFFF" stroke="#111111" stroke-width="1.7"/>',
        f'<path d="M {x0:.1f},{mid1:.1f} A {rx:.1f},{ry:.1f} 0 0 0 {x1:.1f},{mid1:.1f}" fill="none" stroke="#111111" stroke-width="1.5"/>',
        f'<path d="M {x0:.1f},{mid2:.1f} A {rx:.1f},{ry:.1f} 0 0 0 {x1:.1f},{mid2:.1f}" fill="none" stroke="#111111" stroke-width="1.5"/>',
    ])


def draw_neural_block(x: float, y: float, left_col: str, right_col: str) -> str:
    w, h = 28.0, 48.0
    parts = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5.5" fill="#FFFFFF" stroke="#111111" stroke-width="1.6"/>']
    ly = [y + 9.5, y + 19.0, y + 29.0, y + 38.5]
    ry = [y + 13.5, y + 24.0, y + 34.5]
    lx, rx = x + 7.5, x + 20.5
    for y1 in ly:
        for y2 in ry:
            parts.append(f'<line x1="{lx:.1f}" y1="{y1:.1f}" x2="{rx:.1f}" y2="{y2:.1f}" stroke="#64748B" stroke-width="0.65"/>')
    for y1 in ly:
        parts.append(f'<circle cx="{lx:.1f}" cy="{y1:.1f}" r="2.6" fill="#FFFFFF" stroke="{left_col}" stroke-width="1.4"/>')
    for y2 in ry:
        parts.append(f'<circle cx="{rx:.1f}" cy="{y2:.1f}" r="2.6" fill="#FFFFFF" stroke="{right_col}" stroke-width="1.4"/>')
    return "\n".join(parts)


def draw_dense_graph(cx: float, cy: float) -> str:
    parts: List[str] = []
    colors = ["#84C7D0", "#ED6A59", "#F4B183", "#84C7D0", "#ED6A59", "#84C7D0", "#F4B183", "#84C7D0"]
    for idx, col in enumerate(colors):
        ang = math.radians(idx * 45.0 - 90.0)
        nx, ny = cx + 22.0 * math.cos(ang), cy + 22.0 * math.sin(ang)
        parts.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#1E293B" stroke-width="1.05"/>')
        parts.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="3.9" fill="{col}" stroke="#111111" stroke-width="1.15"/>')
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.5" fill="#FDE68A" stroke="#111111" stroke-width="1.4"/>')
    return "\n".join(parts)


def draw_sparse_graph(cx: float, cy: float) -> str:
    kept = [(cx - 10, cy - 10), (cx + 12, cy - 2), (cx + 6, cy + 16), (cx - 14, cy + 10)]
    pruned = [(cx - 24, cy - 12), (cx + 22, cy - 14), (cx - 16, cy + 22)]
    parts: List[str] = []
    for px, py in pruned:
        parts.append(f'<line x1="{kept[0][0]:.1f}" y1="{kept[0][1]:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="#CBD5E1" stroke-width="0.95" stroke-dasharray="2.2,1.6"/>')
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.1" fill="#F1F5F9" stroke="#94A3B8" stroke-width="1.0"/>')
    for i, j in [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]:
        parts.append(f'<line x1="{kept[i][0]:.1f}" y1="{kept[i][1]:.1f}" x2="{kept[j][0]:.1f}" y2="{kept[j][1]:.1f}" stroke="#0F172A" stroke-width="1.45"/>')
    for x, y in kept:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.9" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.35"/>')
    return "\n".join(parts)


def draw_shield_check(cx: float, cy: float) -> str:
    path = f"M {cx:.1f},{cy-14:.1f} L {cx+12:.1f},{cy-9.5:.1f} L {cx+12:.1f},{cy+1:.1f} Q {cx+12:.1f},{cy+10.5:.1f} {cx:.1f},{cy+15:.1f} Q {cx-12:.1f},{cy+10.5:.1f} {cx-12:.1f},{cy+1:.1f} L {cx-12:.1f},{cy-9.5:.1f} Z"
    chk = f"M {cx-5.0:.1f},{cy+0.5:.1f} L {cx-1.2:.1f},{cy+4.5:.1f} L {cx+5.8:.1f},{cy-4.0:.1f}"
    return (
        f'<path d="{path}" fill="#E6F4EA" stroke="#2E7D32" stroke-width="1.6"/>\n'
        f'<path d="{chk}" fill="none" stroke="#2E7D32" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def build(out_dir: Path) -> Path:
    layer_dir = out_dir / "layers"
    layer_dir.mkdir(parents=True, exist_ok=True)

    l01 = f'<rect x="0.05" y="0.05" width="{W - 0.1:.2f}" height="{H - 0.1:.2f}" fill="#FFFFFF"/>'

    l02 = "\n".join([
        # Pure-vector soft shadows (no SVG <filter>)
        '<rect x="56" y="16" width="576" height="148" rx="16" fill="#000000" fill-opacity="0.05"/>',
        '<rect x="56" y="190" width="576" height="154" rx="16" fill="#000000" fill-opacity="0.05"/>',
        # Main containers
        '<rect id="box_baseline" x="53" y="13" width="576" height="148" rx="16" fill="#FFFFFF" stroke="#C87028" stroke-width="1.6"/>',
        '<rect id="box_proposed" x="53" y="187" width="576" height="154" rx="16" fill="#FFFFFF" stroke="#7A2840" stroke-width="1.6"/>',
        # Inner stage frames in Proposed box
        '<rect id="stage_offline" x="148" y="236" width="144" height="86" rx="12" fill="#F8FAFC" stroke="#2B5B84" stroke-width="1.45"/>',
        '<rect id="stage_online" x="316" y="236" width="174" height="86" rx="12" fill="#FFFDFD" stroke="#B91C1C" stroke-width="1.45"/>',
        # Pill badges
        '<rect id="pill_offline" x="196" y="313" width="48" height="17" rx="6" fill="#A5F3FC" stroke="none"/>',
        '<rect id="pill_online" x="374" y="313" width="58" height="17" rx="6" fill="#FECDD3" stroke="none"/>',
        draw_ribbon_badge(42, 16, "#F38B2A", "#C87028"),
        draw_ribbon_badge(42, 190, "#E05A5A", "#7A2840"),
    ])

    l03 = "\n".join([
        # Row 1 connectors
        line_arrow(118, 96, 152, 96),
        line_arrow(242, 96, 276, 96),
        line_arrow(364, 96, 398, 96),
        line_arrow(464, 96, 494, 96),
        line_arrow(536, 96, 566, 96),
        # Row 2 connectors
        line_arrow(118, 279, 145, 279),
        line_arrow(195, 272, 236, 272, color="#0284C7", sw=1.4),
        line_arrow(236, 286, 195, 286, color="#2E7D32", sw=1.4),
        line_arrow(292, 279, 314, 279),
        line_arrow(396, 279, 418, 279),
        line_arrow(490, 279, 514, 279),
        line_arrow(548, 279, 570, 279),
    ])

    l04 = "\n".join([
        # Row 1 components
        draw_database(96, 96),
        '<rect id="card_dense_feat" x="156" y="70" width="84" height="52" rx="6" fill="#EFF6FF" stroke="#1E3A8A" stroke-width="1.3"/>',
        '<line x1="156" y1="86" x2="240" y2="86" stroke="#1E3A8A" stroke-width="1.1"/>',
        '<line x1="198" y1="86" x2="198" y2="122" stroke="#1E3A8A" stroke-width="1.0"/>',
        draw_dense_graph(320, 96),
        draw_neural_block(416, 72, "#EA580C", "#16A34A"),
        '<circle cx="515" cy="96" r="18" fill="#FEF3C7" stroke="#D97706" stroke-width="1.6"/>',
        '<circle cx="588" cy="96" r="18" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.6"/>',
        # Row 2 components
        draw_database(96, 279),
        '<circle cx="176" cy="279" r="15" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.5"/>',
        draw_shield_check(262, 279),
        # Top-K dense slots
        '<rect x="330" y="254" width="60" height="14" rx="3" fill="#FECACA" stroke="#7F1D1D" stroke-width="1.1"/>',
        '<rect x="330" y="272" width="60" height="14" rx="3" fill="#BFDBFE" stroke="#1E3A8A" stroke-width="1.1"/>',
        '<rect x="330" y="290" width="60" height="14" rx="3" fill="#FDE68A" stroke="#92400E" stroke-width="1.1"/>',
        draw_sparse_graph(452, 279),
        draw_neural_block(518, 255, "#1D4ED8", "#16A34A"),
        '<circle cx="590" cy="279" r="18" fill="#DCFCE7" stroke="#15803D" stroke-width="1.6"/>',
    ])

    l05 = "\n".join([
        text_el(54, 30, "1", size=16.0, color="#FFFFFF", weight="bold", family="Helvetica"),
        text_el(54, 204, "2", size=16.0, color="#FFFFFF", weight="bold", family="Helvetica"),
        '<text x="342" y="33.5" font-family="Times New Roman" font-size="13.8" font-weight="bold" font-style="italic" text-anchor="middle" fill="#111111">'
        'Conventional <tspan fill="#7C3AED">Dense Graph</tspan> &amp; <tspan fill="#C00000">Online Prompting</tspan> Pipelines</text>',
        '<text x="342" y="207.5" font-family="Times New Roman" font-size="13.8" font-weight="bold" font-style="italic" text-anchor="middle" fill="#111111">'
        'Proposed <tspan fill="#1D4ED8">Offline Verified</tspan> &amp; <tspan fill="#B91C1C">Sparse Dual-Branch</tspan> Framework</text>',

        # Row 1 labels
        text_el(96, 62, "Raw Graph", size=11.4, color="#C87028", weight="bold", style="italic"),
        text_el(198, 56, "Noisy Features", size=11.4),
        text_el(198, 78, "Dense Matrix", size=9.2, family="Helvetica", parent="card_dense_feat"),
        text_el(177, 104, "0 1 0", size=9.2, family="Helvetica", parent="card_dense_feat"),
        text_el(219, 104, "1 0 1", size=9.2, family="Helvetica", parent="card_dense_feat"),
        text_el(320, 56, "Unpruned Hub", size=11.4),
        text_el(320, 136, "Signal Dilution", size=10.5, color="#475569"),
        text_el(430, 56, "Encoder", size=11.4, style="italic"),
        text_el(515, 56, "Calibration", size=11.2),
        text_el(515, 96, "Drift", size=9.5, color="#B45309", weight="bold", family="Helvetica"),
        text_el(588, 56, "Alert", size=11.4, color="#DC2626", weight="bold", style="italic"),
        text_el(588, 96, "FP!", size=10.2, color="#DC2626", weight="bold", family="Helvetica"),

        # Row 2 labels
        text_el(96, 244, "Input Graph", size=11.4),
        text_el(220, 224, "Offline Rule Synthesis", size=11.6),
        text_el(176, 279, "LLM", size=9.5, color="#1D4ED8", weight="bold", family="Helvetica"),
        text_el(216, 258, "Propose", size=9.8, color="#0284C7", weight="bold", style="italic"),
        text_el(216, 300, "Verify", size=9.8, color="#2E7D32", weight="bold", style="italic"),
        text_el(220, 321.5, "Offline", size=9.6, weight="bold", style="italic", parent="pill_offline"),
        text_el(360, 224, "Top-K Support", size=11.4),
        text_el(360, 261, "Slot 1", size=8.6, family="Helvetica"),
        text_el(360, 279, "Slot 2", size=8.6, family="Helvetica"),
        text_el(360, 297, "Slot K", size=8.6, family="Helvetica"),
        text_el(452, 224, "Sparse Graph", size=11.4),
        text_el(403, 321.5, "Online", size=9.6, weight="bold", style="italic", parent="pill_online"),
        text_el(532, 232, "Dual-Branch", size=10.8, style="italic"),
        text_el(532, 244, "Model", size=10.8, style="italic"),
        text_el(590, 244, "Calibrated", size=11.4, color="#15803D", weight="bold", style="italic"),
        text_el(590, 279, "OK", size=10.2, color="#15803D", weight="bold", family="Helvetica"),
        text_el(590, 314, "Sub-ms", size=9.5, color="#15803D", weight="bold", family="Helvetica"),
    ])

    (layer_dir / "01_bg.svg").write_text(wrap_svg(l01), encoding="utf-8")
    (layer_dir / "02_containers.svg").write_text(wrap_svg(l02), encoding="utf-8")
    (layer_dir / "03_connectors.svg").write_text(wrap_svg(l03), encoding="utf-8")
    (layer_dir / "04_components.svg").write_text(wrap_svg(l04), encoding="utf-8")
    (layer_dir / "05_text_math.svg").write_text(wrap_svg(l05), encoding="utf-8")

    combined = wrap_svg("\n".join([l01, l02, l03, l04, l05]))
    combined_path = out_dir / "demo_architecture_combined.svg"
    combined_path.write_text(combined, encoding="utf-8")
    return combined_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a 5-layer SVG demo figure for `paper-figure`.")
    parser.add_argument("--out-dir", default="./demo_out", help="Directory to write layers/ and combined SVG")
    args = parser.parse_args()
    out_dir = Path(args.out_dir).expanduser().resolve()
    combined = build(out_dir)
    print(f"Wrote {combined} and 5 layers in {out_dir / 'layers'}")


if __name__ == "__main__":
    main()
