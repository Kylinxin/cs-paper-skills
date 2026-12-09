# Round-2 Yardstick Continuity Re-Review Protocol

When verifying a revised manuscript after Round 1:

1. **Preserve the Yardstick**: Reuse the exact Round-1 reviewer roles and finding IDs (`B1..Bk`, `M1..Mm`, `m1..mn`). Do not silently drop unresolved items.
2. **Strict Status Table**: For every Round-1 ID, assign one status backed by exact line anchors in the revised `.tex`/`.bib`:
   - `RESOLVED` — Root cause eliminated and verified in text/equations/tables.
   - `PARTIALLY RESOLVED` — Addressed superficially or missing one required piece (state exact remaining gap).
   - `UNRESOLVED` — Still present or avoided.
3. **Stress-Test New Material**: Actively audit any newly introduced formulas, definitions, citations, or tables for new edge-case counterexamples or scope drift.
4. **Updated Readiness Rating**: Issue one of `Ready`, `Minor Polish`, `Major Revision`, or `Reject`.
