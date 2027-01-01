# Implementation Plan: Sequential Row Numbering & Detailed Plan Header Rename

**Branch**: `060-finance-table-row-numbers` | **Date**: 2027-01-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/060-finance-table-row-numbers/spec.md`

## Summary

Update `static/finance-status.html` and `static/finance-status.js` to rename `Detailed Plan Table` to `Detailed Plan`, add `#` as the first column of `#bp-detail-table` and `#vehicle-loan-payments-table`, and render 1-based sequential row numbers (`idx + 1`) across visible rows in `renderBudgetDetails()` and `renderVehicleLoanPayments()` (updating empty-state `colSpan`s to `9` and `8`).

## Technical Context

**Language/Version**: HTML5, Vanilla ES6+ JavaScript, Python 3.x (tests)  
**Testing**: `node --check static/finance-status.js` + `python -m unittest tests/test_finance_status_ui.py tests/test_budget_planner.py tests/test_vehicle_loan.py -v`  
**Constraints**: Pure UI change; preserve clickable column sorting and existing Print `@media print` action-column hiding (`th:last-child, td:last-child`).

## Constitution Check

- **II. Lightweight Vanilla Frontend**: Pass — pure HTML/JS.
- **XIV. Mandatory Type-Aware Table Sorting**: Pass — `#` is an un-sorted display index column (matching Gold Purchase Details `#`) so clicking any sortable column re-numbers visible rows `1..N` cleanly.
