# Target Venue Checklists (CS / Security / AI)

## 1. IEEE Transactions (e.g., IEEE TDSC, TIFS, TKDE, TPAMI)
- **Layout**: `\documentclass[journal]{IEEEtran}` (2-column; single column `3.5 in`, double column `7.16 in`), Abstract <= 250 words, `\begin{IEEEkeywords}`, `\IEEEPARstart` drop-cap.
- **Captions & Floats**: Table captions **above** (`TABLE I`), Figure captions **below** (`Fig. 1.`), cite every float in prose before it appears. Use `booktabs` three-line tables (no vertical rules `|`).
- **Pseudocode**: Wrap `algorithmicx`/`algpseudocodex` cleanly (check float compatibility with `IEEEtran`).
- **Security Expectations**: Explicit threat model (adversary goal, knowledge, capability, TCB assumptions), anti-leakage protocol, multi-seed evaluation, ablations, complexity/latency overhead, and limitations/ethics subsection.

## 2. Security Conferences (IEEE S&P, ACM CCS, USENIX Security, NDSS)
- **Threat Model First**: Explicitly separate Trusted Computing Base (TCB), adversary control surface, and residual/out-of-scope threats (never hide residual risks behind tautological definitions).
- **Adaptive Adversaries**: Evaluate against adaptive attackers who know the defense rules, not only static/oblivious baselines.
- **Artifact & Ethics**: Include explicit ethical considerations and reproducibility/artifact availability statements.

## 3. ML / Data Mining Conferences (NeurIPS, ICML, ICLR, KDD)
- **Statistical Rigor**: Report mean ± std across >= 3–5 seeds; run paired significance checks when improvements are tight.
- **No Test Leakage**: Fit scalers, feature selectors, hyperparameters, and decision thresholds strictly on train/validation splits; keep unlabeled/background graph nodes intact in topology (mask only in loss/metrics).
- **Config vs. Sensitivity**: Clearly distinguish fixed default hyperparameters from post-hoc sensitivity sweep optima.
