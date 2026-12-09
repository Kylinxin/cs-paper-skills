# CS / Security / AI Peer-Review Rubric

## 1. Blocking Rejection Triggers
1. **Temporal or Data Leakage**: Test-set leakage into normalization, feature/prompt synthesis, graph construction, self-edge inclusion, or decision threshold tuning.
2. **Formal Contradiction or TCB Circularity**: Claiming guarantees (e.g., classical non-interference) contradicted by the system's own mechanisms (e.g., declassification), or hiding an untrusted component inside the trusted computing base.
3. **Strawman Positioning or Missing Direct Competitors**: Mischaracterizing strong existing baselines or omitting closely related concurrent/recent methods.
4. **Unfair Baseline Evaluation**: Mismatched splits, unequal tuning budgets, or silently filtering unlabeled/hard samples.
5. **Unverified Numbers or Hallucinated Citations**: Any unresolved failure from `check_numbers.py` or `bib_verify.py`.
6. **Salvage by Trivialization**: Claiming security or optimality guarantees only by defining away the primary residual attack surface without bounding or analyzing it.

## 2. Six-Axis Scoring Guide (1–5)
- **Problem & Threat Realism** (1–5)
- **Formal Soundness & Notation Closure** (1–5)
- **Experimental Rigor & Anti-Leakage** (1–5)
- **Novelty & Fair Positioning** (1–5)
- **Claim-Evidence Alignment** (1–5)
- **Presentation & Reproducibility** (1–5)
