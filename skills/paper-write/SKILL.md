---
name: paper-write
description: "CS paper drafting: Evidence-Locked paragraph plans, venue formatting checklists (IEEE/ACM/Security/ML), vector figures, and statistical reporting."
---

# paper-write

Use this skill to plan and draft paper sections (Abstract through Conclusion), design publication figures, and format statistical results.

## Quick Usage
> "Use `paper-write` to build an evidence-locked outline and draft Section III (Method) for IEEE Transactions."

## Workflow

### 1. Evidence-Locked Drafting (Before Writing Prose)
Build a 4-tuple plan for each paragraph (see `references/evidence_locked_drafting.md`):
- **Claim**: One concrete, falsifiable technical point.
- **Anchor**: Exact Table, Figure, Equation, result log, or verified `\cite{}` key.
- **Boundary**: Scope condition or assumption (prevents overclaiming).
- **Transition**: Logical link from the previous paragraph and to the next.

### 2. Follow Venue & Section Conventions
Load `references/venue_checklists.md` (IEEE Transactions, S&P/CCS/USENIX, NeurIPS/ICML/KDD).
- **Abstract (150–250 words)**: Self-contained single paragraph (no `\cite`, no undefined acronyms).
- **Introduction**: Stakes -> Paradigm bottlenecks -> Core insight -> Method & threat/eval scope -> Numbered contributions matching Experiments 1-to-1 -> Paper organization.
- **Method & Notation**: Define every symbol before first use; never overload symbols across structures.
- **Experiments**: State anti-leakage splits explicitly; report `mean ± std` across seeds and paired significance tests when margins are close; separate fixed defaults from sensitivity optima.

### 3. Publication Figures & Visual QA
- For complex architecture diagrams, 1:1 reference-figure replication, and same-skeleton content refactoring via Adobe Illustrator MCP (`.ai` + `.pdf`), switch to **`paper-figure`**.
- Export cropped vector PDFs (`pdf.fonttype = 42`) at exact column width (IEEE: `3.5 / 7.16 in`; ACM: `3.33 / 7.0 in`; NeurIPS: `5.5 in`) with colorblind-safe palettes plus distinct markers/linestyles.
- Render 200 DPI PNG previews via `paper-check` and inspect every image against `references/vlm_visual_qa_checklist.md`.

### 4. Prose Hygiene
- Avoid `"not X, but Y"` framing, participial tails (`", thereby highlighting..."`), promotional puffery (`pivotal`, `delve`, `tapestry`, `seamless`), and empty abstract triads. Never fabricate numbers or citations.
- After drafting any section, run **`paper-check`** immediately before asking for **`paper-review`**.
