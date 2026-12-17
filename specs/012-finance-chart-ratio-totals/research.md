# Research: Asset Class Total Row & 40:60 Chart Ratio

**Feature**: `012-finance-chart-ratio-totals` | **Date**: 2026-12-17

## Decisions

### 1. 40:60 Responsive Grid in `.charts-row`
- **Decision**: Set `.charts-row` to `grid-template-columns: 2fr 3fr;` (40% : 60%) on desktop/tablet viewports, with `@media (max-width: 768px) { .charts-row { grid-template-columns: 1fr; } }` for mobile stacking.
- **Rationale**: `2fr 3fr` gives an exact 40:60 split while accounting for the grid `gap` cleanly without horizontal overflow.

### 2. Pinned Total Row in `Asset Class Breakdown` via `<tfoot>`
- **Decision**: Add `<tfoot id="line-items-foot"></tfoot>` to the **Asset Class Breakdown** table and render `Total` (spanning the two label columns via `colspan="2"` or `<td>Total</td><td></td>`) plus summed `Current Status`, `Previous Month`, and `Monthly Progress (Δ)`.
- **Rationale**: Matches `Fund-Type Progress` (`#fund-summary-foot`) and keeps the Total row pinned at the bottom during sorting (`FR-002`).
