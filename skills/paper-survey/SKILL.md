---
name: paper-survey
description: "CS literature survey: build Related Work dimension matrices and position baselines without strawmanning."
---

# paper-survey

Use this skill during literature research, Related Work structuring, or baseline selection.

## Quick Usage
> "Use `paper-survey` to build a Related Work comparison matrix for these papers and identify the concrete research gap."

## Workflow

1. **Define 4–6 Comparison Axes**: Choose orthogonal technical axes (e.g., threat model, isolation boundary, data split, computational overhead) rather than summarizing papers chronologically. Load `references/related_work_matrix.md`.
2. **Build the Comparison Matrix**: Compare representative prior methods across every axis, explicitly crediting where strong competitors already succeed.
3. **Derive the Research Gap**: State the gap directly from empty or conflicting matrix cells—never from vague assertions ("few studies explore X").
4. **Anchor Foundations & Baselines**: Pair recent 2024–2026 baselines with classical foundational citations when using formal terms. Verify every BibTeX entry via `paper-check` before citing.
