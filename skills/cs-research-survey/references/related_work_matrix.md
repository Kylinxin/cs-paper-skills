# Related Work Dimension Matrix Template

Use a structured comparison matrix before drafting the Related Work or Introduction paragraphs.

## 1. Matrix Design Rules
- Include **4–6 binary or categorical axes** tied directly to your problem formulation.
- Include at least **one axis where prior work is strong** (avoids strawman bias).
- Every cell must be backed by a verified paper section, equation, or table—never guessed from a title or abstract alone.

## 2. Example Skeleton (Security / Systems / ML)

| Method / Venue | Paradigm | Formal Guarantee / Scope | Dynamic / Runtime Adaptivity | Primary Overhead | Verified Bottleneck |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Method A (Conf '24) | Model-level | Probabilistic | High | Low | Bypassable under adaptive attacks |
| Method B (Conf '25) | System-level | Deterministic (static plan) | Partial | Medium | Upfront full-plan compilation limits open-ended replanning |
| **Proposed** | **Hybrid / Runtime** | **Scoped invariant + bound** | **High** | **Measured** | **Explicitly stated residual scope** |

## 3. Anti-Strawman Checklist
- Did I check whether the closest competing work already supports a mechanism I claim as novel?
- Did I distinguish what a prior benchmark actually evaluated (e.g., year/model scope) from later defenses it did not test?
- Are classical foundational citations included for formal terms (lattices, non-interference, causal bounds, complexity classes)?
