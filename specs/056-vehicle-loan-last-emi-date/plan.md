# Implementation Plan: Vehicle Loan Projected Last EMI Date in Pending Transactions

**Branch**: `056-vehicle-loan-last-emi-date` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/056-vehicle-loan-last-emi-date/spec.md`

## Summary

Extend `computeVehicleLoanMetrics(loan, payments)` and `renderVehicleLoanSummaryMetrics()` in `static/finance-status.js` to compute `pendingLastEmiDate` (`YYYY-MM-10`) from the latest `Completed` payment with positive non-null `interestPayment` (falling back to `firstInstallmentDate` minus 1 month) plus `pendingTx` months, and render `<pendingTx> (Last EMI: YYYY-MM-10)` in `#vl-pend-tx` whenever `pendingTx > 0`.

## Technical Context

**Language/Version**: Vanilla JavaScript (ES6+), Python 3.x (tests)  
**Primary Dependencies**: Existing Patoli MotoHub Flask app + Node.js v24 (for JS unit tests & syntax check)  
**Storage**: N/A (client-side derived metric from existing `vehicleLoanCache` and `vehicleLoanPayments`)  
**Testing**: `node --check static/finance-status.js` + `python -m unittest tests/test_vehicle_loan.py tests/test_finance_status_ui.py -v`  
**Target Platform**: Desktop & Mobile web browsers  
**Project Type**: Flask + Vanilla JS web application  
**Performance Goals**: Instant client-side date arithmetic (<1ms)  
**Constraints**: Preserve existing Loan Summary calculations, `#vl-pend-tx` element ID, and live DOM synchronization on all mutations  
**Scale/Scope**: Targeted update to `static/finance-status.js` and `tests/test_vehicle_loan.py`

## Constitution Check

- **II. Lightweight Vanilla Frontend**: Pass — pure vanilla JS date arithmetic, no external libraries.
- **IV. Minimalist Dependency Policy**: Pass — zero new dependencies.
- **V. Simplicity & Maintainability**: Pass — small helper `computeProjectedLastEmiDate(loan, payments, pendingTx)` integrated into `computeVehicleLoanMetrics`.
- **VI. Documentation Synchronization**: Pass — no API endpoints or schema changes.
- **XI. Dashboard Access-Control Classification Check**: Pass — `Login Required: Yes` (resides inside existing `@login_required` Finance Status Tracker).

## Project Structure

### Documentation (this feature)

```text
specs/056-vehicle-loan-last-emi-date/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
static/
└── finance-status.js   # computeProjectedLastEmiDate() + renderVehicleLoanSummaryMetrics()

tests/
└── test_vehicle_loan.py  # JS unit tests for anchor selection, prepayment exclusion, fallback, rollover, zero/null
```

## Complexity Tracking

No constitution violations or architectural complexity additions.
