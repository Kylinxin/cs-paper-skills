#!/usr/bin/env python3
"""Scheme 1 Publication-Ready Matplotlib Style & Vector Export Helper.

Enforces journal physical dimensions, editable vector text (pdf.fonttype=42, svg.fonttype='none'),
colorblind-safe academic palettes, and simultaneous PDF + SVG + 300-DPI PNG output for
Illustrator 1:1 refinement and Visual QA.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib as mpl
import matplotlib.pyplot as plt

# Physical widths in inches for major venues
VENUE_WIDTHS_IN: Dict[str, float] = {
    "ieee_single": 3.50,
    "ieee_double": 7.16,
    "nature_single": 3.50,   # 89 mm
    "nature_double": 7.20,   # 183 mm
    "neurips": 5.50,
}

# Colorblind-safe academic palettes (Okabe-Ito & Muted IEEE/NPG)
PALETTES: Dict[str, List[str]] = {
    "ieee_muted": ["#1D4ED8", "#DC2626", "#059669", "#D97706", "#7C3AED", "#0891B2", "#4B5563"],
    "okabe_ito": ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#333333"],
    "nature_npg": ["#3C5488", "#E64B35", "#00A087", "#4DBBD5", "#F39B7F", "#8491B4", "#7E6148"],
}


def apply_pub_style(
    font_family: str = "Helvetica",
    base_pt: float = 8.0,
    palette: str = "ieee_muted",
) -> List[str]:
    """Configure global matplotlib rcParams for crisp, Illustrator-editable vector plots."""
    colors = PALETTES.get(palette, PALETTES["ieee_muted"])
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": [font_family],
            "mathtext.fontset": "stixsans" if font_family in ("Helvetica", "Arial") else "stix",
            "font.size": base_pt,
            "axes.titlesize": base_pt + 1.0,
            "axes.labelsize": base_pt + 0.5,
            "xtick.labelsize": base_pt - 0.5,
            "ytick.labelsize": base_pt - 0.5,
            "legend.fontsize": base_pt - 0.5,
            "axes.linewidth": 0.8,
            "grid.linewidth": 0.5,
            "grid.alpha": 0.35,
            "lines.linewidth": 1.4,
            "lines.markersize": 4.2,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.prop_cycle": mpl.cycler(color=colors),
            "figure.constrained_layout.use": True,
            # Critical for Adobe Illustrator editability & journal submission
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.03,
        }
    )
    return colors


def pub_figsize(venue: str = "ieee_single", aspect: float = 0.72) -> Tuple[float, float]:
    w = VENUE_WIDTHS_IN.get(venue, 3.50)
    return (round(w, 3), round(w * aspect, 3))


def save_pub_figure(
    fig: plt.Figure,
    out_stem: str | Path,
    export_svg: bool = True,
    export_png: bool = True,
    png_dpi: int = 300,
) -> Dict[str, str]:
    """Save synchronized vector PDF + Illustrator-editable SVG + Visual-QA PNG."""
    stem = Path(out_stem).expanduser().resolve()
    stem.parent.mkdir(parents=True, exist_ok=True)
    # Enforce ASCII basename for Illustrator MCP compatibility
    stem.name.encode("ascii")

    saved: Dict[str, str] = {}
    pdf_path = stem.with_suffix(".pdf")
    fig.savefig(pdf_path, format="pdf")
    saved["pdf"] = str(pdf_path)

    if export_svg:
        svg_path = stem.with_suffix(".svg")
        fig.savefig(svg_path, format="svg")
        saved["svg"] = str(svg_path)

    if export_png:
        png_path = stem.with_suffix(".png")
        fig.savefig(png_path, format="png", dpi=png_dpi, facecolor="white")
        saved["png"] = str(png_path)

    return saved
