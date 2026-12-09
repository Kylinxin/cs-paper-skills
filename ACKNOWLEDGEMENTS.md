# Acknowledgements

`cs-paper-skills` distills practical workflows and deterministic checks for computer science research papers. Several methodological ideas in this repository draw inspiration from open-source projects and academic writing scholarship:

- **Wikipedia "Signs of AI Writing" & `blader/humanizer`** — Inspiration for structural AI-prose heuristics implemented independently in `skills/paper-check/scripts/deai_check.py`.
- **`markrussinovich/refchecker` & `federicodeponte/opendraft`** — Inspiration for multi-source bibliography cross-checking, chimeric citation detection, and arXiv-to-published upgrade warnings in `skills/paper-check/scripts/bib_verify.py`.
- **`SakanaAI/AI-Scientist-v2`** — Inspiration for the render-and-inspect VLM visual QA loop in `paper-write` and `skills/paper-check/scripts/check_figures_vlm.py`.
- **`ResearAI/DeepReviewer-v2`** — Inspiration for tool-grounded, line-anchored adversarial peer review in `paper-review`.
- **`WenyuChiou/academic-writing-skills` & `Imbad0202/academic-research-skills`** — Inspiration for evidence-locked paragraph planning and venue style calibration in `paper-write`.
- **`stanford-oval/storm`** — Inspiration for perspective-driven dimension matrices in `paper-survey`.
- **`ie3jp/illustrator-mcp-server`** (MIT) — Open-source Adobe Illustrator MCP server that powers the native `.ai`/`.pdf` vector assembly step in `paper-figure`.
- **Published Reference Figure Showcase** — The top reference panel of `assets/demo_replication_compare.png` reproduces Figure 1 from *UniDetect: LLM-Driven Universal Fraud Detection across Heterogeneous Blockchains* strictly for non-commercial methodological comparison; copyright of that original reference panel remains with its original authors and is excluded from this repository's MIT License.
- **Jason B. Thatcher** (*"Rules for Writing Elite Information Systems Papers"*, 2024) — Framing, skim-test, and intro-conclusion alignment heuristics.

All `SKILL.md` files, reference checklists, subagent specs, and Python scripts in this repository are written from scratch under the MIT License.
