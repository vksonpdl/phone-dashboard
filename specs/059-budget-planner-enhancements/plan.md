# Implementation Plan: Budget Planner Enhancements

**Branch**: `059-budget-planner-enhancements` | **Date**: 2027-01-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/059-budget-planner-enhancements/spec.md`

## Summary

Extend `modules/budget_planner.py`, `static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`, `docs/api.md`, and tests (`tests/test_budget_planner.py`, `tests/test_finance_status_ui.py`) to add the encrypted `isDefault` (`Default`) column, `POST /api/v1/finance/budget-planner/clone` + **Clone Budget** button, remove `Cash` from `Type of Payment`, and append a `Total` footer row to the Summary Table.

## Technical Context

**Language/Version**: Python 3.x (Flask, PostgreSQL), HTML5/CSS3/Vanilla ES6+ JS  
**Primary Dependencies**: Flask, `cryptography.fernet` (`modules/finance_crypto.py`)  
**Storage**: PostgreSQL `budget_planner_items` with `ALTER TABLE ... ADD COLUMN IF NOT EXISTS is_default TEXT`  
**Testing**: `unittest` (`tests/test_budget_planner.py`, `tests/test_finance_status_ui.py`) + `node --check static/finance-status.js`  
**Constraints**: Backward-compatible handling of legacy `NULL` `is_default`, `@finance_auth_required`, confirmation popup before Clone Budget, `<tfoot>` total row unaffected by sorting

## Constitution Check

- **I–II, V–VI, VIII, XI, XIII–XIV**: All pass (`docs/api.md` updated, `requestConfirmation` on Clone Budget, `/api/v1/` versioned, `<tfoot>` keeps `Total` row pinned at bottom while `<tbody>` sorts).

## Project Structure

```text
specs/059-budget-planner-enhancements/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── budget_planner_clone_api.md
└── checklists/
    └── requirements.md

modules/budget_planner.py
static/finance-status.html
static/finance-status.css
static/finance-status.js
docs/api.md
tests/test_budget_planner.py
tests/test_finance_status_ui.py
```
