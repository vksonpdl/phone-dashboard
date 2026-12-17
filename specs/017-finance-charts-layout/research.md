# Research: Finance Dashboard Charts Layout

## Decision 1: Shared Donut Chart Renderer

- **Decision**: Extract a parameterized `renderDonutChart(...)` helper in `static/finance-status.js` shared by both `renderAllocationChart()` (**Fund Type Allocation**) and `renderAssetAllocationChart()` (**Asset Class Type Allocation**).
- **Rationale**: Both charts share identical SVG donut geometry, legend layout, positive-only filtering with an exclusion note, and hover/click slice readout behavior. Parameterizing one helper eliminates duplicated SVG/event code and guarantees visual and behavioral parity.
- **Alternatives Considered**: Copying `renderAllocationChart()` for asset classes. Rejected due to code duplication.

## Decision 2: 50:50 Grid & Full-Width Trend Row

- **Decision**: Change `.charts-row` in `static/finance-status.css` from `grid-template-columns: 2fr 3fr` to `grid-template-columns: 1fr 1fr` (collapsing to `1fr` on `@media (max-width: 768px)`), place **Fund Type Allocation** (left) and **Asset Class Type Allocation** (right) inside `.charts-row`, and place **Fund-Type Progress Over Time** in a `.chart-full-row` card directly beneath `.charts-row`.
- **Rationale**: Preserves responsive stacking on mobile while giving both allocation donuts equal 50:50 width on desktop/tablet and giving the multi-month trend chart 100% width below them.
- **Alternatives Considered**: Using nested flexboxes. Rejected because CSS Grid `1fr 1fr` is already established in `.charts-row` and guarantees exact 50:50 sizing.
