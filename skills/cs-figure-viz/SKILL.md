---
name: cs-figure-viz
description: "Publication-grade vector figure design (IEEE/ACM/NeurIPS column sizing), mandatory 3-step VLM visual QA loop, and rigorous statistical reporting."
---

# CS Publication Figures & VLM Visual QA

Use this skill when designing, exporting, or auditing paper figures and statistical plots.

## Core Data-Integrity Guardrails
- Never alter, hide, drop, or cherry-pick raw observations to make a plot look cleaner.
- Document error bars explicitly (e.g., mean ± std across 5 seeds, or 95% bootstrap CI) in the figure caption.
- Use redundant visual encoding (distinct markers, line styles, or hatches alongside colorblind-safe palettes such as Okabe-Ito) so every plot remains legible in grayscale.

## Mandatory 3-Step VLM Visual QA Loop

Never accept a plotting script's output blindly—always inspect the rendered image:

1. **Export Cropped Vector PDF at Target Column Width**:
   - IEEEtran: `3.5 in` (single-column) or `7.16 in` (double-column).
   - ACM: `3.33 in` (single-column) or `7.0 in` (double-column).
   - NeurIPS: `5.5 in` (`\textwidth`).
   - Embed TrueType fonts (`pdf.fonttype = 42`, `ps.fonttype = 42`) and use `bbox_inches="tight"`.
2. **Render 200 DPI PNG Previews**:
   ```bash
   python3 -B <cs-latex-gate>/scripts/check_figures_vlm.py main.tex --venue ieee --render-preview /tmp/fig_preview
   ```
3. **Multimodal Inspection**: Open every rendered PNG with your agent's image-reading tool and check all 6 criteria in `references/vlm_visual_qa_checklist.md`. If any defect appears, fix the plotting script, re-export, re-render, and re-inspect until clean.

## Statistical Reporting Hygiene
- Report variance (`mean ± std`) across seeds; when margins are tight, run paired significance tests (e.g., paired Wilcoxon signed-rank or paired t-test after checking normality) and report exact p-values / effect sizes rather than writing "significantly outperforms" without a test.
