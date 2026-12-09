# 6-Point VLM Visual QA Checklist

Inspect every rendered 200 DPI PNG preview against all 6 pass/fail items:

1. **Post-Shrink Font Legibility**: After scaling into the target venue column width (`scale >= 0.45x`), tick labels, legend text, and bar annotations remain >= 7pt effective size.
2. **Zero Collisions or Clipping**: No overlapping tick labels, cut-off axis titles, legend boxes occluding data curves, or cropped subplot borders.
3. **Colorblind & Grayscale Resilience**: Series remain distinguishable via line style, marker shape, or bar hatch even without color.
4. **Honest Axes & Units**: Every axis states its metric and unit; truncated or log axes are explicitly noted; error bars are clearly defined.
5. **Layout Balance**: Consistent margins across multi-panel subplots, shared legends where appropriate, and no wasted whitespace.
6. **Self-Contained Caption**: The caption states the experimental setup and primary takeaway so a skimming reviewer understands the figure without hunting through body text.
