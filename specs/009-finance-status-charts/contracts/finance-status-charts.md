# UI Contract: Finance Status Charts

**Location**: `static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js` (within **Index / Summary** tab, immediately after **Fund-Type Progress** and before **Asset Class Breakdown**).

## Layout & Interactive Elements

1. **Two-Column Charts Row (`.charts-row`)**:
   - Grid with 2 equal columns on desktop/tablet (`grid-template-columns: repeat(auto-fit, minmax(320px, 1fr))`), stacking to 1 column on narrow mobile screens.
2. **Chart 1 — Fund-Type Allocation (Round Donut)**:
   - Displays positive `typeOfFund` allocations for `selectedMonth`, legend with values & percentages, omission note for non-positive categories, and interactive hover/click readout.
3. **Chart 2 — Fund-Type Progress Over Time (Multi-Series Line)**:
   - Header includes `<select id="chart-range-select">` with options `1y` (`Last 1 Year`, default), `2y` (`2 Years`), `3y` (`3 Years`), `5y` (`5 Years`), `10y` (`10 Years`), `all` (`Complete`).
   - Plots continuous monthly `Current Status` per `typeOfFund` with gaps for `null`/missing months, zero baseline when negative values exist, legend, and interactive hover/click month readout showing exact values or `"Missing"`.
