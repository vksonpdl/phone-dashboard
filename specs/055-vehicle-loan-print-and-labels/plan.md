# Implementation Plan: Vehicle Loan Print Action, Label Cleanup, and Payment Modal Auto-Interest

**Branch**: `055-vehicle-loan-print-and-labels` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/055-vehicle-loan-print-and-labels/spec.md`

## Summary

Refine the Vehicle Loan tab in `static/finance-status.html`, `static/finance-status.css`, and `static/finance-status.js`:
1. Add a **Print** button directly to the left of **Refresh** in the Vehicle Loan action bar calling `window.print()`, backed by `@media print` CSS rules in `static/finance-status.css`.
2. Rename Section 1's heading in Loan Summary from `Stored Loan Details` to `Loan Details` and remove redundant `Completed ` / `Pending ` prefixes from the 4 attribute labels in each Section 2 subsection (`Principal Payment`, `Interest Payment`, `Total`, `Transactions`).
3. Reorder the Loan Payment Details modal fields so `Principal Payment` sits directly above `Interest Payment`, and auto-compute `Interest Payment = Math.max(0, EMI Amount - Principal Payment).toFixed(2)` on `input` events on `EMI Amount` or `Principal Payment`, preserving manual override.

## Technical Context

**Language/Version**: HTML5, Vanilla CSS3, Vanilla JavaScript (ES6+), Python 3.x (tests)  
**Primary Dependencies**: Flask (existing app), Node.js v24 (syntax check / JS unit tests)  
**Storage**: N/A (no database or API schema changes)  
**Testing**: `python -m unittest tests/test_vehicle_loan.py tests/test_finance_status_ui.py` + `node --check static/finance-status.js`  
**Target Platform**: Desktop & Mobile web browsers + print media (Letter/A4)  
**Project Type**: Flask + Vanilla JS/CSS web application  
**Performance Goals**: Instant client-side interest calculation (<1ms on input) and native `window.print()` rendering  
**Constraints**: Preserve existing element IDs, `@finance_auth_required`, Fernet encryption, clickable column sorting, and confirmation modals  
**Scale/Scope**: Frontend-only refinements scoped to Vehicle Loan tab & modal (`static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`) plus UI tests (`tests/test_finance_status_ui.py`, `tests/test_vehicle_loan.py`)

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — no backend module changes needed.
- **II. Lightweight Vanilla Frontend**: Pass — pure HTML, CSS `@media print`, and vanilla JS.
- **V. Simplicity & Maintainability**: Pass — minimal, targeted DOM/CSS/JS changes.
- **VI. Documentation Synchronization**: Pass — no API endpoints changed; `docs/api.md` unaffected.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: Pass — existing payment modal save/delete confirmation popups remain intact; Print is read-only.
- **XI. Dashboard Access-Control Classification Check**: Pass — `Login Required: Yes` (resides inside existing `@login_required` Finance Status Tracker).
- **XIV. Mandatory Type-Aware Table Sorting**: Pass — existing Loan Payment History table sorting remains intact.

## Project Structure

### Documentation (this feature)

```text
specs/055-vehicle-loan-print-and-labels/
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
├── finance-status.html   # Print button, Loan Details heading, unprefixed labels, reordered modal fields
├── finance-status.css    # @media print rules for clean Vehicle Loan printing
└── finance-status.js     # Print button click handler & auto-interest calculation on EMI/Principal input

tests/
├── test_finance_status_ui.py  # UI assertions for Print button, Loan Details heading, unprefixed labels, modal order
└── test_vehicle_loan.py       # JS calculation test for auto-interest clamping & rounding
```

## Complexity Tracking

No constitution violations or architectural complexity additions.
