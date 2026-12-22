# Implementation Plan: Loan Summary Subsections & Pending Recalculation Fix

**Branch**: `054-vehicle-loan-sections-and-recalc` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/054-vehicle-loan-sections-and-recalc/spec.md`

## Summary

Split the Vehicle Loan **Loan Summary** card (`static/finance-status.html`, `static/finance-status.css`) with a themed horizontal divider (`<hr class="loan-summary-divider" />`) into **Section 1 — Stored Loan Details** (housing `#vehicle-loan-edit-btn` in Section 1's header) and **Section 2 — Calculated Payment Breakdown** (`#vehicle-loan-calculated-section` with read-only Completed & Pending grids). Add `parseNumericValue(val)` in `static/finance-status.js` (stripping commas/`₹`) and ensure every payment `POST`, `PUT`, and `DELETE` immediately updates `vehicleLoanPayments` and re-runs `renderVehicleLoanSummaryMetrics()` so all Completed and Pending metrics update in real time.

## Technical Context

**Language/Version**: HTML5, CSS3, Vanilla JS (Python 3.x `unittest`)  
**Primary Dependencies**: Existing Finance Status Tracker SPA — zero new dependencies  
**Storage**: N/A (reuses `/api/v1/finance/vehicle-loan` & `/api/v1/finance/vehicle-loan/payments`)  
**Testing**: Python `unittest` (`tests.test_finance_status_ui`, `tests.test_vehicle_loan`)  
**Target Platform**: Desktop & mobile browsers (Light and Dark themes)  
**Project Type**: Modular Flask web application  
**Performance Goals**: Instantaneous (<1ms) DOM update on payment mutations  
**Constraints**: Zero new dependencies (Constitution IV); Edit button scoped strictly to Section 1  
**Scale/Scope**: Touches `static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`, `tests/test_finance_status_ui.py`

## Constitution Check

- **II. Lightweight Vanilla Frontend**: PASS
- **V. Simplicity & Maintainability**: PASS
- **XI. Dashboard Access-Control Classification Check**: PASS (`Login Required: Yes`)

## Project Structure

```text
specs/054-vehicle-loan-sections-and-recalc/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── vehicle-loan-sections-ui.md
└── tasks.md
```

**Structure Decision**: Frontend refinement across `static/finance-status.*` and `tests/test_finance_status_ui.py`.
