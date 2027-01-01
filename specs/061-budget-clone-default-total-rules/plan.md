# Implementation Plan: Budget Planner Clone Budget Default-Based Total Rules

**Branch**: `061-budget-clone-default-total-rules` | **Date**: 2027-01-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/061-budget-clone-default-total-rules/spec.md`

## Summary

Update `clone_budget_items()` in `modules/budget_planner.py` so `total_amt = round(float(item["totalAmount"]), 2) if item["isDefault"] else 0.0`, `paid_amount = 0.0`, and `pending_amount = total_amt`; update the Clone confirmation message in `static/finance-status.js`, `docs/api.md`, and `tests/test_budget_planner.py`.

## Technical Context

**Language/Version**: Python 3.x (Flask), Vanilla JS  
**Testing**: `unittest` (`tests/test_budget_planner.py`, `tests/test_finance_status_ui.py`) + `node --check static/finance-status.js`  
**Constraints**: Preserve `@finance_auth_required`, Fernet encryption on all sensitive fields, and case-insensitive duplicate skipping.

## Constitution Check

- **V. Simplicity & Maintainability**: Pass — single-line conditional in `clone_budget_items()`.
- **VI. Documentation Synchronization**: Pass — `docs/api.md` updated in same change.
