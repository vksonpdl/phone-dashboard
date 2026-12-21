# Phase 0 Research: Gold Purchase Dual-Axis Chart

## Decisions

### 1. Vanilla Inline SVG Dual-Axis Combo Chart
- **Decision**: Render an inline `<svg viewBox="0 0 720 260">` dual-axis combo chart inside `#gold-chart-body` using existing CSS theme variables (`--chart-grid`, `--chart-axis`, `--text`, `--muted`, `--surface`, `--border`).
- **Rationale**: Matches `#chart-trend` in `static/finance-status.js`, requires zero external CDN/npm dependencies (Constitution II & IV), scales responsively on desktop and mobile, and automatically adapts to Light/Dark mode.

### 2. Same-Date Aggregation & Single-Point Handling
- **Decision**: Group `state.gold.entries` by `purchaseDate`, sort ascending (`localeCompare`), sum `purchaseAmount` and `weightGrams` per date, and compute `goldRate = totalWeight > 0 ? totalAmount / totalWeight : 0`. For a single date (`n === 1`), center the bar and marker horizontally and draw a single-point marker without a zero-length polyline error.
- **Rationale**: Produces clean, chronological dual-axis scales even when multiple purchases occur on one day or when only one purchase exists.

### 3. Floating Tooltip + Readout Bar
- **Decision**: Include both a floating `#gold-chart-tooltip` positioned near the hovered/tapped column and a `.chart-readout` (`#gold-chart-readout`) below the header, displaying Date, Purchase Amount (`₹`), Weight Purchased (`g` to 4 decimals), and Gold Rate (`₹/g`).
- **Rationale**: Works seamlessly with both mouse hover on desktop and touch tap on mobile screens.
