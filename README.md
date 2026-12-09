# cs-paper-skills

[English](README.md) | [简体中文](README_zh.md)

Clean, standalone **Agent Skills**, deterministic Python checks, and adversarial reviewer specs for computer science papers: survey, drafting, LaTeX gating, figures, simulated peer review, and rebuttal.

Follows the standard `skills/<name>/SKILL.md` layout—works directly with Antigravity, Claude Code, Codex CLI, Cursor, and any `SKILL.md`-compatible harness.

## Install

### Option 1: Universal Skills CLI (Recommended)

```bash
# Install all 6 skills globally
npx skills add Kylinxin/cs-paper-skills -g

# Inspect available skills or install a single skill
npx skills add Kylinxin/cs-paper-skills --list
npx skills add Kylinxin/cs-paper-skills --skill cs-latex-gate -g
```

### Option 2: Direct Script / Manual Copy (No Node.js Required)

```bash
git clone https://github.com/Kylinxin/cs-paper-skills.git
cd cs-paper-skills

./install.sh --target agy --with-agents      # Antigravity (~/.gemini/config/skills + agents)
./install.sh --target claude --with-agents   # Claude Code (~/.claude/skills + agents)
./install.sh --target codex                  # Codex CLI (~/.codex/skills)
./install.sh --target cursor                 # Cursor (./.cursor/skills)
./install.sh --target agents                 # Shared ~/.agents/skills
```

Optional: append `rules/PAPER_ROUTER.md` into your harness `AGENTS.md` / `CLAUDE.md` for automatic stage routing.

## Skills Included

| Stage | Skill | What It Does |
| :--- | :--- | :--- |
| **1. Survey** | `cs-research-survey` | Related Work dimension matrices and fair anti-strawman baseline positioning. |
| **2. Drafting** | `cs-paper-architect` | Evidence-Locked Drafting (4-tuple paragraph plans) and IEEE/ACM/Security/ML checklists. |
| **3. Figures** | `cs-figure-viz` | Column-width vector PDF guidelines + 3-step VLM visual QA and statistical reporting. |
| **4. Hard Gate** | `cs-latex-gate` | Deterministic Python checks (`deai_check.py`, `check_numbers.py`, `bib_verify.py`, `check_figures_vlm.py`). |
| **5. Review** | `cs-adversarial-review` | Isolated multi-seat peer review (`agents/redteam-critic.md`, `agents/formal-scholastic.md`) and Round-2 re-review. |
| **6. Rebuttal** | `cs-rebuttal-craft` | 4-step point-by-point responses (Affirm -> Mechanism -> Evidence -> Anchors) and difficult-comment handling. |

## Deterministic Gate Scripts

Pure Python 3 standard library (`check_figures_vlm.py` optionally uses `PyMuPDF` or `pdftoppm` for PNG previews):

```bash
S=skills/cs-latex-gate/scripts
python3 -B $S/deai_check.py main.tex --strict                           # D1-D6 de-AI & Unicode dash lint
python3 -B $S/check_numbers.py main.tex --results-dir ./results         # Prose <-> table <-> log consistency & bold-best
python3 -B $S/bib_verify.py references.bib --tex main.tex --online      # Local + DBLP / OpenAlex / CrossRef audit
python3 -B $S/check_figures_vlm.py main.tex --venue ieee --render-preview /tmp/fig_preview
```

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE) — see [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) for inspirations.
