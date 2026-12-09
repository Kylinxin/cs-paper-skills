---
name: cs-research-survey
description: "CS literature survey, Related Work dimension matrices, and fair anti-strawman baseline positioning before paper drafting."
---

# CS Research Survey & Literature Positioning

Use this skill during topic scoping, Related Work organization, or baseline selection for computer science research papers.

## Core Principles

1. **Axis-Driven Synthesis, Never Laundry Lists**: Organize prior work along explicit technical dimensions (e.g., threat model, isolation boundary, data split, computational cost), never one-sentence-per-paper chronological summaries.
2. **Anti-Strawman Rule**: Accurately represent the strongest capabilities of competing methods before stating their real bottleneck. Verify claims against the actual paper text or published repository.
3. **Foundational + Current Anchor Balance**: Pair recent 2024–2026 baselines with classical theoretical foundations (e.g., core formal security, optimization, or systems papers) when introducing formal terminology.
4. **Zero Unverified Citations**: Never invent titles, authors, DOIs, or publication venues. Verify every BibTeX entry with `cs-latex-gate` (`bib_verify.py --online`) before drafting.

## Workflow

1. **Define Comparison Axes**: Pick 4–6 orthogonal technical axes that distinguish existing approaches and motivate your design. Load `references/related_work_matrix.md` for templates.
2. **Build the Comparison Matrix**: Populate a Markdown/LaTeX table comparing representative prior works across every axis (explicitly marking supported, partial, or absent capabilities).
3. **Derive the Research Gap**: State the concrete gap directly from the empty/conflicting cells of the matrix—not from vague assertions ("little work has studied X").
4. **Lock Baseline Selection**: List the strongest fair comparators across each paradigm (e.g., model-level vs. system-level, static vs. temporal) with identical data splits and tuning budgets.
