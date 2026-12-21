# Implementation Plan: Gold Purchase Dual-Axis Chart

**Branch**: `047-gold-purchase-chart` | **Date**: 2026-12-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/047-gold-purchase-chart/spec.md`

## Summary

Add a responsive, dual-axis vanilla SVG combo chart (`#gold-chart-card`) directly above the **Gold Purchase Details** section on the Gold Purchase tab of `static/finance-status.html`. The chart aggregates `state.gold.entries` chronologically by `purchaseDate`, plots **Purchase Amount (₹)** as vertical bars on the left Y-axis and **Weight Purchased (g)** as a line with markers on the right Y-axis, provides interactive hover/tap tooltips and a readout bar showing Date, Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g), handles empty/single-point datasets cleanly, and re-renders automatically on every load, add, edit, or delete.

## Technical Context

**Language/Version**: Vanilla JavaScript (ES6+), HTML5, CSS3 (Python 3.x `unittest` for UI checks)  
**Primary Dependencies**: None — uses inline SVG matching existing Finance Status Tracker charts (Constitution II, IV)  
**Storage**: N/A (consumes `state.gold.entries` from `/api/v1/gold-purchase/entries`)  
**Testing**: Python `unittest` (`tests.test_finance_status_ui`, `tests.test_gold_purchase`)  
**Target Platform**: Desktop & mobile web browsers (Light and Dark themes)  
**Project Type**: Modular Flask web application (`static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`)  
**Performance Goals**: Instantaneous (<16ms) SVG render on data load/mutation  
**Constraints**: Zero external chart libraries (Constitution II, IV); reuse existing `/api/v1/gold-purchase/entries` payload; match Light/Dark CSS variables  
**Scale/Scope**: Frontend-only addition in `static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`, and `tests/test_finance_status_ui.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **II. Lightweight Vanilla Frontend**: PASS — Uses pure inline SVG, HTML, and CSS matching `#chart-trend` and `#chart-allocation`.
- **IV. Minimalist Dependency Policy**: PASS — Zero new third-party libraries.
- **V. Simplicity & Maintainability**: PASS — Self-contained `renderGoldPurchaseChart()` helper driven by `state.gold.entries`.
- **XI. Dashboard Access-Control Classification Check**: PASS — `Login Required: Yes` inherited from `/finance` and `/api/v1/gold-purchase/entries`.
- **XIII. API Versioning Standard**: PASS — Reuses existing `/api/v1/gold-purchase/entries` response without new or unversioned routes.

## Project Structure

### Documentation (this feature)

```text
specs/047-gold-purchase-chart/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── gold-purchase-chart-ui.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
static/
├── finance-status.html      # #gold-chart-card placed directly above Gold Purchase Details
├── finance-status.css       # Dual-axis chart container, tooltip, bar/marker hover styles
└── finance-status.js        # buildGoldChartSeries(), renderGoldPurchaseChart(), tooltip/tap interactions

tests/
└── test_finance_status_ui.py # Assertions for chart placement, SVG/tooltip controls, and live re-render hook
```

**Structure Decision**: Frontend-only enhancement in `static/finance-status.*` and `tests/test_finance_status_ui.py`.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
