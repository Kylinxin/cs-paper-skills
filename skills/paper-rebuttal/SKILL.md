---
name: paper-rebuttal
description: "Point-by-point peer-review rebuttal drafting using the 4-step Response Law, difficult-comment playbook, and manuscript-response consistency verification."
---

# paper-rebuttal

Use this skill to turn reviewer comments into an auditable response letter and synchronized manuscript revisions.

## Quick Usage
> "Use `paper-rebuttal` to draft point-by-point replies for Reviewer 1–3 comments and track every manuscript edit."

## 4-Step Response Law (Mandatory Order per Comment)

1. **Affirm / Acknowledge**: Validate the reviewer's concern constructively without empty flattery or defensiveness.
2. **Mechanism-Level Reasoning**: Explain the concrete technical mechanism, assumption, or root cause.
3. **Quantitative / Experimental Evidence**: Present real numbers, ablations, or proofs (**analytical prose MUST precede any boxed table, figure, or excerpt**).
4. **Exact Manuscript Anchors**: Cite exact Section, Equation, Table, Figure, and page/line locations.

## Core Rules
- Preserve reviewer IDs and wording verbatim; reply in the exact order given.
- Reuse underlying evidence across overlapping comments, **never copy-paste reply prose** (answer each reviewer from their specific angle).
- Load `references/difficult_comments.md` when handling infeasible experiment requests, reviewer misunderstandings, contradictory comments, or polite disagreements.
- Re-run **`paper-check`** on the revised manuscript and verify clean compilation of both `main.tex` and `response-letter.tex` before finalizing.
