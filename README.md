# cs-paper-skills

[English](README.md) | [简体中文](README_zh.md)

Five clean, easy-to-remember **Agent Skills** for the computer science paper lifecycle—survey, writing, deterministic self-checking, adversarial peer review, and rebuttal.

Follows the standard `skills/<name>/SKILL.md` layout and drops directly into Antigravity, Claude Code, Codex CLI, Cursor, or any `SKILL.md`-compatible harness.

## The 5 Skills

| Stage | Skill | What It Does | Example Prompt |
| :--- | :--- | :--- | :--- |
| **1. Survey** | `paper-survey` | Related Work dimension matrices & fair baseline positioning | *"Use `paper-survey` to build a comparison matrix for these papers."* |
| **2. Write** | `paper-write` | Evidence-Locked drafting, IEEE/ACM/ML checklists, figures & stats | *"Use `paper-write` to outline and draft Section III."* |
| **3. Self-Check** | `paper-check` | One-command `check_all.py`: de-AI, numbers, bib & figure previews | *"Run `paper-check` on `main.tex` and `references.bib`."* |
| **4. Review** | `paper-review` | Isolated multi-seat peer review (`redteam-critic` + `formal-scholastic`) & Round-2 re-review | *"Use `paper-review` to review `main.tex` strictly."* |
| **5. Rebuttal** | `paper-rebuttal` | 4-step point-by-point replies & difficult-comment playbook | *"Use `paper-rebuttal` to draft replies to Reviewers 1–3."* |

## Install

### Option 1: Universal Skills CLI (Recommended)

```bash
# Install all 5 skills globally
npx skills add Kylinxin/cs-paper-skills -g

# List available skills or install one
npx skills add Kylinxin/cs-paper-skills --list
npx skills add Kylinxin/cs-paper-skills --skill paper-check -g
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
