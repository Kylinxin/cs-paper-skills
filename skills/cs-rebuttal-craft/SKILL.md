---
name: cs-rebuttal-craft
description: "Structured point-by-point peer-review rebuttal drafting (4-step Response Law), difficult-comment strategies, and manuscript-response consistency verification."
---

# CS Peer-Review Rebuttal Craft

Use this skill when responding to real peer-review comments and synchronizing manuscript edits with a point-by-point response letter.

## 4-Step Reviewer Response Law (Mandatory Order)

Structure every single comment response in this exact four-step order:

1. **Affirm / Acknowledge**: Validate the reviewer's observation constructively without empty flattery or defensiveness.
2. **Mechanism-Level Reasoning**: Explain the concrete technical mechanism, assumption, or root cause behind the question or fix.
3. **Quantitative / Experimental Evidence**: Provide verified measurements, ablations, or formal derivations (**analytical prose MUST precede any boxed table, figure, or revised excerpt**).
4. **Exact Manuscript Anchors**: Cite exact Section, Equation, Table, Figure, and page/line locations of the corresponding revision.

## Core Rebuttal Rules
- Preserve reviewer IDs and comment wording verbatim; reply in the exact order given.
- Reuse underlying experimental evidence across overlapping comments, **never copy-paste reply prose** (answer each reviewer from the angle of their specific concern).
- Admit real limitations directly and bound future work honestly; load `references/difficult_comments.md` when facing impossible experiment requests, conflicting reviewers, or polite technical disagreements.
- Avoid `"not ... but ..."` framing, vague placeholders (`TBD`), or unverified metrics.
- Before finalizing, re-run `cs-latex-gate` on the revised manuscript and verify that both `main.tex` and `response-letter.tex` compile cleanly with zero undefined references.
