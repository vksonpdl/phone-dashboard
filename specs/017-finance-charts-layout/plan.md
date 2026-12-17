# Implementation Plan: Finance Dashboard Charts Layout

**Branch**: `017-finance-charts-layout` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/017-finance-charts-layout/spec.md)

**Input**: Feature specification from `/specs/017-finance-charts-layout/spec.md`

## Summary

Update the **Index / Summary** charts layout in the Finance Status Tracker SPA (`/finance-status`) by renaming **Fund-Type Allocation** to **Fund Type Allocation**, adding a matching **Asset Class Type Allocation** donut chart grouped by `assetClassType`, arranging both allocation charts side by side in a 50:50 `.charts-row` (`grid-template-columns: 1fr 1fr`), and moving **Fund-Type Progress Over Time** to a full-width row directly beneath them (above **Fund-Type Progress**).

## Technical Context

**Language/Version**: HTML5, CSS3, Vanilla ES6+ JavaScript (frontend); Python 3.11+ / Flask (UI blueprint & tests)  
**Primary Dependencies**: Flask, standard library (`unittest`), zero external frontend libraries  
**Storage**: N/A (client-side aggregation over existing `GET /api/v1/financial-status` response in `state.items`)  
**Testing**: `python -m unittest discover -s tests`  
**Target Platform**: Android (Termux) & Desktop browsers  
**Project Type**: Single-repo Flask web application + SPA  
**Performance Goals**: Instant client-side SVG rendering on period/range changes  
**Constraints**: Pure vanilla HTML/CSS/JS & inline SVG (Constitution Principle II); documentation synchronized in same change (Constitution Principle VI)  
**Scale/Scope**: 12+ asset classes, 6 fund types, 33+ monthly periods

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — changes are confined to `static/finance-status.{html,css,js}`, `tests/test_finance_status_ui.py`, and `docs/features.md`.
- **II. Zero-Dependency Frontend**: Pass — uses pure inline SVG and vanilla JS, extracting a shared `renderDonutChart()` helper to avoid duplicating donut rendering logic.
- **III. Defensive System Access**: Pass — no OS/system calls.
- **IV. Configuration Hygiene**: Pass — no environment variables or secrets.
- **V. Verification & Simplicity**: Pass — reuses existing `state.items` data and shared donut helper.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` will be updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/017-finance-charts-layout/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── finance-charts-layout.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
static/
├── finance-status.html          # Rename chart title, add Asset Class Type Allocation card, move Trend card below
├── finance-status.css           # Update .charts-row to 1fr 1fr (50:50) and add .chart-full-row
└── finance-status.js            # Shared renderDonutChart() helper + renderAssetAllocationChart()

tests/
└── test_finance_status_ui.py    # Assert new chart titles, IDs, and DOM order

docs/
└── features.md                  # Update Index / Summary charts layout description
```

**Structure Decision**: Reuse the existing `static/finance-status.{html,css,js}` SPA files and `tests/test_finance_status_ui.py` test suite.

## Complexity Tracking

No constitution violations.
