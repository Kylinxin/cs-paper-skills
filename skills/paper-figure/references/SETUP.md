# Setup & Prerequisites for `paper-figure`

Because `paper-figure` produces native, editable **Adobe Illustrator (`.ai`)** and print-ready **PDF** figures, Route A relies on a desktop installation of Adobe Illustrator bridged via MCP.

Run the built-in environment doctor at any time to see what is ready on your machine:

```bash
python3 skills/paper-figure/scripts/doctor_figure_env.py
```

---

## 1. Prerequisite Matrix

| Dependency | Status | Purpose | Install Command / Link |
| :--- | :--- | :--- | :--- |
| **Adobe Illustrator** (2024 / 2025, macOS or Windows) | **Required** (Route A) | Native `.ai` assembly, font preflight, crisp `.pdf` / 300 DPI `.png` export | [Adobe Creative Cloud](https://www.adobe.com/products/illustrator.html) |
| **Node.js `>= 20.0.0`** | **Required** (Route A) | Runs `illustrator-mcp-server` (and optional Playwright lint) | `brew install node` / [nodejs.org](https://nodejs.org/) |
| **`illustrator-mcp-server`** (MIT) | **Required** (Route A) | 66-tool MCP server controlling desktop Illustrator | [ie3jp/illustrator-mcp-server](https://github.com/ie3jp/illustrator-mcp-server) (`npx -y illustrator-mcp-server`) |
| **Python `>= 3.9`** + `pillow`, `numpy` | **Required** (Route A & B) | `ref_probe.py` coordinate/HEX probe & `visual_diff.py` QA | `pip install pillow numpy` |
| `matplotlib` | **Required** (Route B only) | Journal-calibrated data figures (`mpl_pub_style.py`) | `pip install matplotlib` |
| `playwright-core` + Chromium | Optional (Recommended) | Pixel-exact DOM bounding-box overlap detection in `svg_lint.py` (otherwise auto-falls back to pure-Python `--static-only`) | `npm i -g playwright-core && npx playwright-core install chromium-headless-shell` |
| Local **TeX Live** (`latex` + `dvisvgm`) **or** **Docker** (`texlive/texlive:latest`) | Optional | Compiles multi-term LaTeX formulas into pure-vector `<path>` SVG fragments (`tex_math_batch.py`) | `brew install --cask mactex-no-gui` **or** `docker pull texlive/texlive:latest` |
| **Poppler** (`pdftoppm`, `pdfinfo`) | Optional (Recommended) | High-DPI reference PDF cropping & compiled paper page visual QA | macOS: `brew install poppler` / Ubuntu: `sudo apt install poppler-utils` |

> **No Adobe Illustrator installed?** You can still run `ref_probe.py`, `tex_math_batch.py`, `svg_lint.py`, `visual_diff.py`, and `mpl_pub_style.py`, then convert the generated `*_combined.svg` to PDF via Inkscape (`inkscape fig.svg --export-filename=fig.pdf`) or CairoSVG. However, native layered `.ai` files, Illustrator preflight font checks, and exact 1:1 visual fidelity require Adobe Illustrator + `illustrator-mcp-server`.

---

## 2. Configure `illustrator-mcp-server` for Your Agent Harness

> **Note on MCP tool prefixes:** Depending on your harness config, tools may appear as `illustrator:import_svg_as_editable`, `mcp__illustrator__import_svg_as_editable`, or `<plugin>_illustrator:import_svg_as_editable`. Always match your local server name.

### Antigravity (`~/.gemini/config/mcp_config.json`)

```json
{
  "mcpServers": {
    "illustrator": {
      "command": "npx",
      "args": ["-y", "illustrator-mcp-server"]
    }
  }
}
```

### Claude Code CLI

```bash
claude mcp add illustrator -- npx -y illustrator-mcp-server
```

### Cursor (`.cursor/mcp.json` or `~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "illustrator": {
      "command": "npx",
      "args": ["-y", "illustrator-mcp-server"]
    }
  }
}
```

### Codex CLI (`~/.codex/config.toml`)

```toml
[mcp_servers.illustrator]
command = "npx"
args = ["-y", "illustrator-mcp-server"]
```

### First-Run Permission Check (macOS)
On macOS, the first time `illustrator-mcp-server` drives Adobe Illustrator via AppleScript/ExtendScript, macOS will prompt for **Automation permission** (Terminal / IDE $\to$ Adobe Illustrator). Click **Allow**, ensure Adobe Illustrator is launched, and verify with a quick `get_document_info` call.

---

## 3. Verify Your Installation

```bash
# 1. Run environment doctor
python3 skills/paper-figure/scripts/doctor_figure_env.py

# 2. Run the sanitized 5-layer demo generator and L1 linter
python3 skills/paper-figure/examples/build_demo_architecture.py --out-dir /tmp/pf_demo
python3 skills/paper-figure/scripts/svg_lint.py --svg /tmp/pf_demo/demo_architecture_combined.svg
```

If `doctor_figure_env.py` reports `[OK]` for Adobe Illustrator, Node.js, Python (`PIL`/`numpy`), and `svg_lint.py` outputs `"passed": true`, your full Route A pipeline is ready.
