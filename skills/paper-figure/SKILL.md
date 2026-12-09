---
name: paper-figure
description: >-
  Publication-grade CS paper vector figures via Adobe Illustrator MCP and Python 5-layer SVG pipelines.
  Use when 1:1 replicating a reference paper figure, refactoring a proven layout with your own paper's
  architecture/symbols, or generating IEEE/ACM/NeurIPS data plots with deterministic L1 geometry linting
  and L2 visual diff QA. Requires Adobe Illustrator desktop + illustrator-mcp-server for the vector pipeline.
---

# paper-figure

Produce publication-ready, fully editable vector figures (`.ai` + `.pdf` + 300 DPI `.png`) for computer science papers without LLM coordinate hallucinations, font drops, or cramped dashboard clutter.

## Prerequisites at a Glance

> **Important:** Route A (architecture & conceptual vector figures) **requires Adobe Illustrator desktop** connected via [`illustrator-mcp-server`](https://github.com/ie3jp/illustrator-mcp-server). Run the environment doctor first (replace `<SKILL_DIR>` with this `paper-figure` directory):
> ```bash
> python3 <SKILL_DIR>/scripts/doctor_figure_env.py
> ```

| Tool | Route A (Vector / Clone) | Route B (Data Plots) | Notes |
| :--- | :---: | :---: | :--- |
| **Adobe Illustrator** (2024/2025, macOS/Win) | **Required** | Optional | Native `.ai` assembly, font preflight, print PDF export |
| **Node.js `>= 20`** + `illustrator-mcp-server` | **Required** | Optional | MCP bridge (`npx -y illustrator-mcp-server`); see [references/SETUP.md](./references/SETUP.md) |
| **Python `>= 3.9`** + `pillow`, `numpy` | **Required** | **Required** | `ref_probe.py` & `visual_diff.py` |
| `matplotlib` | Optional | **Required** | `mpl_pub_style.py` journal presets |
| `playwright-core` + Chromium | Recommended | Optional | Full DOM overlap lint in `svg_lint.py` (falls back to `--static-only`) |
| Local `latex` + `dvisvgm` **or** Docker `texlive/texlive` | Optional | Optional | Pure-vector LaTeX math paths (`tex_math_batch.py`) |
| `poppler` (`pdftoppm`, `pdfinfo`) | Recommended | Recommended | High-DPI PDF figure cropping & compiled-page visual QA |

For copy-paste MCP configs (Antigravity, Claude Code, Cursor, Codex) and fallback behavior without Illustrator, read [references/SETUP.md](./references/SETUP.md).

## Quick Usage
> "Use `paper-figure` to first 1:1 replicate Figure 1 from `ref_paper.pdf`, let me verify the side-by-side diff, and then refactor the exact same layout with our Section 3 architecture."

---

## Core Strategy: Two-Stage Decoupled Cloning

Asking an LLM to mimic a top-venue style *and* invent new paper content in one shot causes layout drift and overcrowded boxes. Always decouple into two stages:

1. **Stage 1 — Pure 1:1 Reference Replication**: Reverse-engineer the reference figure's exact aspect ratio, HEX palette, line weights, font hierarchy, and label budget in a Python 5-layer SVG script. Verify with L1 lint + Illustrator export + L2 side-by-side/overlay visual diff until the template skeleton is rock-solid.
2. **Stage 2 — Same-Skeleton Content Refactoring**: Duplicate the verified Stage 1 script, lock the coordinate grid and label count budget (never exceed the reference text density by >10%), and perform 1-to-1 semantic substitution with your paper's modules, notation, and metrics.

---

## Route A: 6-Step Vector & 1:1 Replication Pipeline

Read [references/PLAYBOOK.md](./references/PLAYBOOK.md) for the exact 5-layer SVG contract and the 6 Illustrator import guardrails before coding.

1. **Reverse-Engineer Reference (`scripts/ref_probe.py`)**
   ```bash
   python3 <SKILL_DIR>/scripts/ref_probe.py --input ref.png --out-dir ./work/probe \
     --sample "zone1:0.20,0.35" "accent:0.50,0.50"
   ```
   Inspect `probe/ref_grid.png` with your multimodal file reader to read exact `[x%, y%, w%, h%]` coordinates and median HEX fills rather than guessing.
2. **Compile Complex Math to Pure Vector Paths (`scripts/tex_math_batch.py`)** *(optional when figure contains multi-term LaTeX notation)*
   ```bash
   python3 <SKILL_DIR>/scripts/tex_math_batch.py --spec ./work/formulas.json --out ./work/math_cache.json --engine auto
   ```
   Uses local `latex + dvisvgm` if installed, or automatically falls back to Docker `texlive/texlive:latest` (`dvisvgm --no-fonts --exact-bbox`).
3. **Generate 5 Decoupled SVG Layers (`build_<fig>.py`)**
   Emit 5 aligned ASCII-named SVGs (`01_bg.svg`, `02_containers.svg`, `03_connectors.svg`, `04_components.svg`, `05_text_math.svg`) plus one `*_combined.svg`. See [examples/build_demo_architecture.py](./examples/build_demo_architecture.py) for a complete, zero-error starter template.
   - Include a `0.05pt`-inset invisible anchor `<rect>` in every layer for `0.00pt` Illustrator registration.
   - Use a single installed font per `<text>` (`Times New Roman`, `Helvetica`, or `Arial`; never comma fallback lists).
   - Never use `dominant-baseline="central"` (compute `y = yc + 0.34 * font_size`) or SVG `<marker>` arrows (draw explicit `<polygon>` arrowheads).
4. **L1 Deterministic Geometry Gate (`scripts/svg_lint.py`)**
   ```bash
   python3 <SKILL_DIR>/scripts/svg_lint.py --svg ./work/fig_combined.svg --min-font-pt 5.5
   ```
   Fix every reported overlap, container overflow, canvas clip, or font error until `"passed": true` (`error_count == 0`).
5. **Serial Adobe Illustrator Assembly & Preflight (Illustrator MCP)**
   Execute **strictly one Illustrator document at a time** (close stale tabs first via `get_document_info` / `close_document`):
   - `create_document(width=W, height=H, color_mode="rgb")`
   - Import layers `01_bg` .. `05_text_math` serially with `import_svg_as_editable(x=0.05, y=0.05, coordinate_system="artboard-web", group=false)`
   - Run `preflight_check` and verify `missing_font == 0` and `broken_link == 0`
   - `save_document` (`.ai`), `export_pdf` (`.pdf`), `export` (300 DPI `.png`, `target="artboard:0"`)
   - `close_document(save=false)` immediately after export to prevent cross-tab export collisions
6. **L2 Visual Diff & Paper-Page QA (`scripts/visual_diff.py` + `pdftoppm`)**
   ```bash
   python3 <SKILL_DIR>/scripts/visual_diff.py --ref ref.png --rendered ./work/fig.png --out-dir ./work/diff
   ```
   Inspect the 300 DPI PNG and `compare_side_by_side.png` / `compare_overlay_50.png` directly with your image reader to catch hairline line-crossings or alignment shifts (1–2 polish passes). After compiling into LaTeX, render the actual paper page with `pdftoppm -png -r 180` and verify single-column/double-column legibility and exact notation consistency against your `.tex` equations and source code.

---

## Route B: Publication Data Plots (`scripts/mpl_pub_style.py`)

For empirical plots (curves, ablations, Pareto frontiers, heatmaps), bind directly to real CSV/JSON logs using `scripts/mpl_pub_style.py`:
- Presets: `ieee_single` (`3.50 in`), `ieee_double` (`7.16 in`), `nature_single` (`3.50 in`), `nature_double` (`7.20 in`), `neurips` (`5.50 in`).
- Colorblind-safe palettes (`ieee_muted`, `okabe_ito`, `nature_npg`), TrueType embedded vector text (`pdf.fonttype = 42`, `svg.fonttype = "none"`), simultaneous `.pdf` + `.svg` + `300 DPI .png` export.
- Need multi-panel callouts or vector polish? Import the exported `.svg` into Illustrator via `import_svg_as_editable`.
