---
name: cs-paper-architect
description: "Evidence-Locked Drafting (4-tuple paragraph plans), target-venue style calibration, and structured CS paper narrative architecture."
---

# CS Paper Architect

Use this skill before and during drafting of Abstract, Introduction, Method, Experiments, Discussion, and Conclusion sections.

## Core Workflow

### Step 1: Lock the Section Evidence Ledger
Before writing prose for any section, build a short 4-tuple plan per paragraph (see `references/evidence_locked_drafting.md`):
- **Claim**: One concrete, falsifiable point this paragraph establishes.
- **Anchor**: Exact Table, Figure, Equation, result log, or verified BibTeX key supporting it.
- **Boundary**: Explicit scope condition or limitation (prevents overclaiming).
- **Transition**: Logical link from the previous paragraph and into the next.

### Step 2: Calibrate to Target Venue
Load `references/venue_checklists.md` for venue-specific constraints (IEEE Transactions, ACM/IEEE Security conferences, NeurIPS/ICML/KDD). Optionally read 1–2 recent accepted papers from the target venue to align register, acronym density, and sentence-length rhythm.

### Step 3: Draft Using CS Narrative Arcs
- **Abstract (150–250 words)**: Single self-contained paragraph (no `\cite`, no undefined acronyms) covering Context/Problem -> Bottleneck -> Method Mechanism -> Quantitative/Formal Result -> Implication.
- **Introduction (4–6 paragraphs)**: Problem & Stakes -> Concrete Failure of Existing Paradigms -> Core Design Insight -> Summary of Method & Threat/Evaluation Scope -> Numbered Contributions (aligned 1-to-1 with Experiments/Analysis) -> Paper Organization.
- **Method**: Explicit Problem Definition & Notation -> System/Model Overview -> Module-by-Module Formalism (define every symbol before first use; never overload notation across structures) -> Complexity & Security/Theoretical Analysis.
- **Experiments**: Setup & Anti-Leakage Protocol -> Main Results (mean ± std across seeds) -> Ablations -> Robustness/Stress Tests -> Sensitivity (separate config defaults from sensitivity optima) -> Overhead & Case Studies.

### Step 4: Prose Discipline & Hand-Off
- Avoid `"not X, but Y"` contrast templates, participial tail bloat (`", thereby highlighting..."`), promotional puffery (`pivotal`, `delve`, `tapestry`, `seamless`), and empty abstract triads.
- Never fabricate metrics, baselines, or citations.
- Immediately after drafting a section, run `cs-latex-gate` deterministic scripts before asking for peer review.
