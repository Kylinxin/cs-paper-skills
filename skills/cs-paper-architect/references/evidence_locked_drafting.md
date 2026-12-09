# Evidence-Locked Drafting & Narrative Framing

## 1. Paragraph 4-Tuple Specification
Before drafting a paragraph, record:

```text
[P#]
Claim:      <Single falsifiable technical point>
Anchor:     <Table X / Fig. Y / Eq. (Z) / results/run.json / \cite{key}>
Boundary:   <Scope condition or explicit assumption>
Transition: <Why this follows P#-1 and motivates P#+1>
```

Rules:
- If `Anchor` is empty for an empirical claim, **stop and verify the experiment or citation first**; do not draft speculative numbers.
- Match verb strength to evidence: use *proves / enforces* only for formal theorems or deterministic mechanisms under stated assumptions; use *achieves / improves / indicates* for empirical benchmark measurements.

## 2. Structural Checks (Skim-Test & Alignment)
- **Skim Test**: Reading only the Abstract, first sentences of each Introduction paragraph, figure/table captions, and Conclusion should convey the exact problem, mechanism, and main evidence.
- **Intro-Conclusion Rhyme**: Every numbered contribution in Section I must map 1-to-1 to a concrete section, theorem, table, or figure later in the paper.
- **Claim-Forward Ordering**: State your core finding first, then qualify its boundary condition—avoid burying results behind stacked caveats or defensive pre-emptive rebuttals.
