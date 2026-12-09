## CS Paper Skills Router (`cs-paper-skills`)

Route each stage of a computer science paper to one skill, and always run `paper-check` before `paper-review`:

- **Literature survey & Related Work matrix** -> `paper-survey`
- **Drafting sections, venue checklists, vector figures & statistics** -> `paper-write`
- **Deterministic self-check (`check_all.py`: de-AI, numbers, bib, figure VLM preview)** -> `paper-check`
- **Simulated adversarial peer review & Round-2 re-review** -> `paper-review` (dispatch `redteam-critic` + `formal-scholastic` in isolated contexts when supported)
- **Point-by-point peer-review rebuttal** -> `paper-rebuttal`
