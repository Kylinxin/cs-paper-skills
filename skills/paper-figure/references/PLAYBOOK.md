# Vector Figure Playbook & Illustrator Guardrails

This playbook documents the exact 5-layer SVG architecture, Adobe Illustrator SVG import workarounds, and L1/L2 QA gates validated across top-venue CS/security papers (IEEE TDSC, KDD, NeurIPS, ICAIF, ACM CCS).

---

## 1. The 5-Layer Editable Vector Contract

Never emit a single flat SVG or call Illustrator MCP primitives box-by-box from raw LLM coordinates. Instead, write a deterministic Python generator (`build_<name>.py`) that emits 5 aligned layers:

| Layer File | Layer Name in `.ai` | Contents |
| :--- | :--- | :--- |
| `01_bg.svg` | `01_bg` | Pure white artboard backdrop (`#FFFFFF`) |
| `02_containers.svg` | `02_containers` | Outer frames, zone cards, dashed ellipses, table grids (assign `id="..."` for `data-parent` overflow checks) |
| `03_connectors.svg` | `03_connectors` | Straight/curved arrows, dashed lines, explicit `<polygon>` arrowheads |
| `04_components.svg` | `04_components` | Vector icons, neural blocks, graph nodes, motif subgraphs, pure-vector shadows |
| `05_text_math.svg` | `05_text_math` | Editable live `<text>` labels + compiled pure-path LaTeX math `<g>` fragments |

Also emit `<name>_combined.svg` combining all 5 layers so `scripts/svg_lint.py` can audit every label against every container in one pass.

---

## 2. Six Hard-Won Adobe Illustrator SVG Guardrails

Every rule below prevents a real Illustrator SVG import defect observed in production:

1. **`0.05pt`-Inset Invisible Anchor Rect (Exact `0.00pt` Layer Registration)**
   - Use an integer canvas (`W x H`, e.g. `664 x 400`).
   - Place `<rect x="0.05" y="0.05" width="{W-0.1:.2f}" height="{H-0.1:.2f}" fill="none" stroke="none"/>` at the top of **every** layer SVG (and match the white rect in `01_bg.svg` to the exact same `0.05pt` inset).
   - Import every layer into Illustrator at `x=0.05, y=0.05` with `coordinate_system="artboard-web"`. Result: exact `0.00pt` cross-layer registration and zero artboard-clipping warnings.

2. **Never Use `dominant-baseline="central"`**
   - Adobe Illustrator ignores or mis-offsets `dominant-baseline="central"` by `2.5–3pt` during SVG import.
   - Compute explicit baselines instead:
     - Horizontal text centered at `yc`: `y = yc + 0.34 * font_size`
     - Vertical `-90°` text centered at `xc`: `x = xc + 0.34 * font_size`

3. **Single Installed `font-family` Per `<text>` (Zero Fallback Lists)**
   - Illustrator does **not** fall back per glyph across comma-separated CSS font lists (`font-family="Times New Roman, serif"`). If the first font lacks a glyph, Illustrator silently drops the character while reporting success.
   - Safe single-font whitelist (macOS & Windows): `Times New Roman`, `Helvetica`, `Arial`.
   - Never embed exotic Unicode math italics (`𝑢`, `𝑣`) or checkmarks (`✓`) inside body fonts; render italics via `font-style="italic"` on ASCII text, draw vector checkmarks as `<path>`, and compile complex math via `scripts/tex_math_batch.py`.

4. **Explicit `<polygon>` Arrowheads (No SVG `<marker>`)**
   - SVG `<marker>` definitions frequently lose orientation, color inheritance, or scale on Illustrator import.
   - Compute exact triangle/chevron vertices in Python and emit `<polygon points="..." fill="..."/>` while shortening the line endpoint by `0.70 * head_len`.

5. **Pure-Vector Soft Shadows (No `<filter>` / `<foreignObject>`)**
   - SVG `<filter>` (Gaussian blur) rasterizes inside Illustrator; `<foreignObject>` is unsupported and dropped.
   - For subtle card depth, place a low-opacity offset vector shape (`fill="#000000" fill-opacity="0.10"`) directly beneath the card.

6. **Strictly Serial Illustrator MCP Discipline**
   - Always check `get_document_info` before starting and close any leftover documents (`close_document(save=false)`).
   - Call Illustrator MCP tools **one at a time** (never parallelize layer imports on the same document).
   - Immediately call `close_document(save=false)` after exporting `.ai`, `.pdf`, and `.png` so the next figure cannot accidentally export the wrong active tab.

---

## 3. Single-Column vs. Double-Column Typography Sizing

Check printed font size before finalizing your artboard width `W`:

- **IEEE Double-Column (`0.75–1.00 \textwidth`, `387–516pt` printed)**:
  - On a `664pt` canvas at `0.75\textwidth` (`387pt`, scale `0.58x`): `10.5pt` SVG text prints at `6.1pt` (crisp), `13.5pt` titles print at `7.8pt`.
- **IEEE Single-Column (`\columnwidth = 252pt` printed)**:
  - On a `588pt` canvas at `252pt` (scale `0.43x`): keep body/table text at `>= 11.2pt` SVG (`>= 4.8–5.0pt` printed), labels `>= 11.8pt`, and subcaptions `>= 13.8pt`. Always visually verify legibility on the actual compiled PDF page rendered via `pdftoppm -png -r 180`.

---

## 4. Two-Tier Verification Loop (L1 + L2)

### L1 — Deterministic Pre-Flight (Must Pass Before Illustrator)
- Run `python3 scripts/svg_lint.py --svg <combined.svg> --min-font-pt 5.5`.
- Checks: ASCII filename, zero `<foreignObject>`, single `font-family`, minimum font size, viewBox clipping, pairwise text/math AABB overlaps, and `data-parent` container containment.
- Target: `"passed": true`, `error_count == 0`.

### L2 — Multimodal Visual QA & Code-Manuscript Audit
- **For 1:1 Replications**: Run `python3 scripts/visual_diff.py --ref ref.png --rendered out.png --out-dir diff/` and inspect `compare_side_by_side.png` + `compare_overlay_50.png` (cyan vs. magenta edges immediately reveal 2–4px drift). Converge within 1–2 targeted coordinate fixes.
- **For Refactored Paper Figures**:
  1. Visually inspect the 300 DPI Illustrator PNG to catch curved/dashed-line crossings, cramped labels, or imbalanced whitespace.
  2. Audit every module name, arrow direction, training-only vs. inference-only path, and math symbol directly against your `.tex` equations and model source code.
  3. Compile the full LaTeX paper, render affected pages with `pdftoppm -png -r 180`, and verify crispness, float alignment, and page budget.
