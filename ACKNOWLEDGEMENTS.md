# Acknowledgements

`cs-paper-skills` distills practical workflows and deterministic checks for computer science research papers. Several methodological ideas in this repository draw inspiration from open-source projects and academic writing scholarship:

- **Wikipedia "Signs of AI Writing" & `blader/humanizer`** — Inspiration for structural AI-prose heuristics (negative parallelism, participial tails, promotional puffery, and empty triads) implemented independently in `scripts/deai_check.py`.
- **`markrussinovich/refchecker` & `federicodeponte/opendraft`** — Inspiration for multi-source bibliography cross-checking, chimeric citation detection, and preprint-to-published venue upgrade warnings in `scripts/bib_verify.py`.
- **`SakanaAI/AI-Scientist-v2`** — Inspiration for the render-and-inspect VLM visual QA loop for publication figures in `cs-figure-viz` and `scripts/check_figures_vlm.py`.
- **`ResearAI/DeepReviewer-v2`** — Inspiration for tool-grounded, line-anchored adversarial peer review in `cs-adversarial-review`.
- **`WenyuChiou/academic-writing-skills` & `Imbad0202/academic-research-skills`** — Inspiration for evidence-locked paragraph planning and target-venue style calibration in `cs-paper-architect`.
- **`stanford-oval/storm`** — Inspiration for perspective-driven dimension matrices in `cs-research-survey`.
- **Jason B. Thatcher** (*"Rules for Writing Elite Information Systems Papers"*, 2024) — Framing, skim-test, and intro-conclusion alignment heuristics.

All `SKILL.md` files, reference checklists, subagent specifications, and Python verification scripts in this repository are written from scratch under the MIT License.
