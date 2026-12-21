# UI Contract: Gold Purchase Dual-Axis Chart

- **Placement**: `#gold-chart-card` inside `#tab-gold`, immediately after `.gold-scheme-card` and directly above `<h2 class="section-title">Gold Purchase Details</h2>`.
- **DOM Elements**:
  - `#gold-chart-card` (`.card.chart-card`)
  - `#gold-chart-readout` (`.chart-readout`)
  - `#gold-chart-body` (`.chart-body.gold-chart-wrap` containing `<svg>` + `#gold-chart-tooltip`)
- **Live Refresh**: `renderGoldPurchaseChart()` is invoked inside `renderGoldEntries()` so every `loadGoldPurchase()`, modal add, inline edit, delete, and refresh updates the chart automatically.
