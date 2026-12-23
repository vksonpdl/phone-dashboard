# Implementation Plan: Vehicle Loan Dynamic Future Schedule & One-Click Insert

**Branch**: `057-vehicle-loan-future-schedule` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/057-vehicle-loan-future-schedule/spec.md`

## Summary

Add client-side future amortization schedule generation (`generateProjectedVehicleLoanPayments(loan, payments)`) in `static/finance-status.js` sharing anchor-date resolution with `computeProjectedLastEmiDate`, render projected rows in `renderVehicleLoanPayments()` with `Status = Pending`, `Notes = Future Payment`, an `Insert` button exclusively on the first projected row, and add `openInsertProjectedPaymentModal(p)` to pre-fill `#vl-pay-form` with `Status = Completed` and empty `Notes`.

## Technical Context

**Language/Version**: Vanilla JavaScript (ES6+), Python 3.x (tests)  
**Primary Dependencies**: Existing Patoli MotoHub Flask app + Node.js v24 (for JS unit tests & syntax check)  
**Storage**: N/A (projected rows live in memory only; inserted rows persist via existing `POST /api/v1/finance/vehicle-loan/payments`)  
**Testing**: `node --check static/finance-status.js` + `python -m unittest tests/test_vehicle_loan.py tests/test_finance_status_ui.py -v`  
**Target Platform**: Desktop & Mobile web browsers  
**Project Type**: Flask + Vanilla JS web application  
**Performance Goals**: Instant client-side schedule generation (<2ms for up to 600 months)  
**Constraints**: Preserve persisted `vehicleLoanPayments` purity for `computeVehicleLoanMetrics`, preserve column-header sorting, and enforce existing confirmation modal + CSRF/auth on `POST`  
**Scale/Scope**: Targeted update to `static/finance-status.js`, `tests/test_vehicle_loan.py`, and `tests/test_finance_status_ui.py`

## Constitution Check

- **II. Lightweight Vanilla Frontend**: Pass — pure vanilla JS schedule generation and DOM rendering.
- **IV. Minimalist Dependency Policy**: Pass — zero new dependencies.
- **V. Simplicity & Maintainability**: Pass — extracts shared anchor-month helper `resolveVehicleLoanAnchorYearMonth()` and `addMonthsToYearMonth10()` so `computeProjectedLastEmiDate()` and `generateProjectedVehicleLoanPayments()` share one code path.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: Pass — `Insert` opens `#vl-pay-modal`, whose submit handler already triggers `requestConfirmation()` before `POST`.
- **XI. Dashboard Access-Control Classification Check**: Pass — `Login Required: Yes` (uses existing secured `/api/v1/finance/vehicle-loan/payments`).
- **XIV. Mandatory Type-Aware Table Sorting**: Pass — projected rows participate in `sortRows(..., state.sort.loanPayments)`.

## Project Structure

```text
specs/057-vehicle-loan-future-schedule/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── checklists/
    └── requirements.md

static/
└── finance-status.js   # shared anchor helpers, generateProjectedVehicleLoanPayments(), renderVehicleLoanPayments(), openInsertProjectedPaymentModal()

tests/
├── test_vehicle_loan.py       # JS unit tests for dynamic schedule generation, final partial EMI, prepayment exclusion, isFirstProjected flag
└── test_finance_status_ui.py  # UI/JS assertions for Insert button & modal defaults
```

## Complexity Tracking

No constitution violations or architectural complexity additions.
