## CS Paper Workflow Router (`cs-paper-skills`)

Route each stage of a computer science research paper to one primary skill and always run deterministic checks before simulated peer review:

- **Literature survey, Related Work dimension matrix & baseline positioning** -> `cs-research-survey`
- **Paper outline, Evidence-Locked Drafting & venue style calibration** -> `cs-paper-architect`
- **LaTeX `.tex`/`.bib` deterministic checks (de-AI, prose-table numbers, multi-source bib, IEEE/ACM figure geometry)** -> `cs-latex-gate`
- **Publication vector figures + mandatory VLM visual QA & statistical reporting** -> `cs-figure-viz`
- **Multi-seat adversarial peer review & Round-2 Yardstick re-review** -> `cs-adversarial-review` (dispatch `redteam-critic` and `formal-scholastic` in isolated contexts when the harness supports subagents)
- **Point-by-point peer-review rebuttal & revision tracking** -> `cs-rebuttal-craft`

**Order invariant**: Never skip `cs-latex-gate` (zero fabricated citations, zero numeric drift, zero AI structural tells) before running `cs-adversarial-review`.
