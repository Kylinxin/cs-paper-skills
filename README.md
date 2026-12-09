# cs-paper-skills

[English](README.md) | [简体中文](README_zh.md)

Six clean, easy-to-remember **Agent Skills** for the computer science paper lifecycle—survey, writing, publication vector figures, deterministic self-checking, adversarial peer review, and rebuttal.

Follows the standard `skills/<name>/SKILL.md` layout and drops directly into Antigravity, Claude Code, Codex CLI, Cursor, or any `SKILL.md`-compatible harness.

## The 6 Skills

| Stage | Skill | What It Does | Example Prompt |
| :--- | :--- | :--- | :--- |
| **1. Survey** | `paper-survey` | Related Work dimension matrices & fair baseline positioning | *"Use `paper-survey` to build a comparison matrix for these papers."* |
| **2. Write** | `paper-write` | Evidence-Locked drafting, IEEE/ACM/ML checklists & statistics | *"Use `paper-write` to outline and draft Section III."* |
| **3. Figure** | `paper-figure` | 1:1 reference-figure vector replication, same-skeleton refactoring & data plots (**requires Adobe Illustrator + MCP**) | *"Use `paper-figure` to 1:1 replicate Fig. 1 of `ref.pdf`, then refactor it with our architecture."* |
| **4. Self-Check** | `paper-check` | One-command `check_all.py`: de-AI, numbers, bib & figure previews | *"Run `paper-check` on `main.tex` and `references.bib`."* |
| **5. Review** | `paper-review` | Isolated multi-seat peer review (`redteam-critic` + `formal-scholastic`) & Round-2 re-review | *"Use `paper-review` to review `main.tex` strictly."* |
| **6. Rebuttal** | `paper-rebuttal` | 4-step point-by-point replies & difficult-comment playbook | *"Use `paper-rebuttal` to draft replies to Reviewers 1–3."* |

## Install

### Option 1: Universal Skills CLI (Recommended)

```bash
# Install all 6 skills globally
npx skills add Kylinxin/cs-paper-skills -g

# List available skills or install one (e.g., paper-figure only)
npx skills add Kylinxin/cs-paper-skills --list
npx skills add Kylinxin/cs-paper-skills --skill paper-figure -g
```

### Option 2: Direct Script (No Node.js Required)

```bash
git clone https://github.com/Kylinxin/cs-paper-skills.git
cd cs-paper-skills

./install.sh --target agy --with-agents      # Antigravity (~/.gemini/config/skills + agents)
./install.sh --target claude --with-agents   # Claude Code (~/.claude/skills + agents)
./install.sh --target codex                  # Codex CLI (~/.codex/skills)
./install.sh --target cursor                 # Cursor (./.cursor/skills)
./install.sh --target agents                 # Shared ~/.agents/skills
```

Optional: append `rules/PAPER_ROUTER.md` to your `AGENTS.md` / `CLAUDE.md` for automatic routing.

---

## Publication Vector Figures (`paper-figure`)

`paper-figure` solves LLM figure clutter and coordinate drift via a **Two-Stage Decoupled Vector Pipeline**:
1. **Stage 1 (1:1 Reference Replication)**: Reverse-engineer a top-venue reference figure (`ref_probe.py`) $\to$ compile complex LaTeX math to pure vector paths (`tex_math_batch.py`) $\to$ generate 5 decoupled SVG layers (`01_bg`..`05_text_math`) $\to$ pass deterministic L1 geometry linting (`svg_lint.py`, 0 overlaps) $\to$ assemble natively in **Adobe Illustrator** via MCP (`.ai` + `.pdf` + 300 DPI `.png`, 0 missing fonts) $\to$ verify with L2 side-by-side & 50% overlay diff (`visual_diff.py`).
2. **Stage 2 (Same-Skeleton Refactoring)**: Lock the verified coordinate grid and label budget from Stage 1, substitute your own paper's modules/symbols 1-to-1, re-run L1 + Illustrator export + L2 PDF-page QA.

### Visual Showcase

**Stage 1 — 1:1 Pure-Vector Replication** (published *UniDetect* Fig. 1 original vs. Illustrator 2025 vector replication):

<img src="assets/demo_replication_compare.png" alt="Stage 1: 1:1 pure-vector replication in Adobe Illustrator" width="760" />

**Stage 2 — Same-Skeleton Content Refactoring** (reproducible from [`skills/paper-figure/examples/build_demo_architecture.py`](skills/paper-figure/examples/build_demo_architecture.py)):

<img src="assets/demo_refactor_pipeline.png" alt="Stage 2: Same-skeleton refactored architecture figure exported from Illustrator" width="760" />

### Prerequisites for `paper-figure`

> **Required for Route A (Illustrator Vector Pipeline):** Desktop **Adobe Illustrator** (2024/2025, macOS or Windows) + **Node.js `>= 20`** + [`illustrator-mcp-server`](https://github.com/ie3jp/illustrator-mcp-server) + Python `pillow`, `numpy`.

| Tool | Requirement | Install / Configure |
| :--- | :--- | :--- |
| **Adobe Illustrator** (macOS / Windows) | **Required** (Route A) | Install Adobe Illustrator desktop (tested on 2024/2025) |
| **Node.js `>= 20`** + **`illustrator-mcp-server`** | **Required** (Route A) | Add MCP server `npx -y illustrator-mcp-server` (full harness configs in [`skills/paper-figure/references/SETUP.md`](skills/paper-figure/references/SETUP.md)) |
| **Python `>= 3.9`** + `pillow`, `numpy` | **Required** (Route A & B) | `pip install pillow numpy` |
| `matplotlib` | **Required** (Route B data plots) | `pip install matplotlib` |
| `playwright-core` + Chromium | Optional (L1 DOM overlap lint) | `npm i -g playwright-core && npx playwright-core install chromium-headless-shell` *(auto-falls back to pure-Python `--static-only`)* |
| Local `latex` + `dvisvgm` **or** Docker `texlive/texlive` | Optional (vector LaTeX math) | `brew install --cask mactex-no-gui` or `docker pull texlive/texlive:latest` |
| `poppler` (`pdftoppm`, `pdfinfo`) | Optional (PDF cropping & page QA) | `brew install poppler` / `sudo apt install poppler-utils` |

Quick MCP config snippet (Antigravity `mcp_config.json` / Cursor `.cursor/mcp.json`):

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

Check your environment and run the 5-layer starter demo in one shot:

```bash
python3 skills/paper-figure/scripts/doctor_figure_env.py
python3 skills/paper-figure/examples/build_demo_architecture.py --out-dir /tmp/pf_demo
python3 skills/paper-figure/scripts/svg_lint.py --svg /tmp/pf_demo/demo_architecture_combined.svg
```

---

## One-Command Self-Check (`paper-check`)

All scripts under `skills/paper-check/scripts/` use the Python 3 standard library (`check_figures_vlm.py` optionally uses `PyMuPDF` or `pdftoppm` for PNG previews):

```bash
# Run all 4 checks together (de-AI, prose-table numbers, online bib, figure previews)
python3 -B skills/paper-check/scripts/check_all.py main.tex \
  --bib references.bib --results-dir ./results --strict --online --render-preview /tmp/figs
```

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE) — see [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).
