# Implementation Plan: Budget Planner Tab in Finance Status Tracker

**Branch**: `058-budget-planner-tab` | **Date**: 2026-12-31 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/058-budget-planner-tab/spec.md`

## Summary

Add the **Budget Planner** tab to Finance Status Tracker (`static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`) backed by a new encrypted Flask Blueprint `modules/budget_planner.py` (`/api/v1/finance/budget-planner`), documented in `docs/api.md`, and verified by `tests/test_budget_planner.py` and `tests/test_finance_status_ui.py`.

## Technical Context

**Language/Version**: Python 3.x (Flask, PostgreSQL via `modules/financial_status.py`), HTML5/CSS3/Vanilla ES6+ JS  
**Primary Dependencies**: Flask, Flask-Login, Flask-WTF, `cryptography.fernet` (`modules/finance_crypto.py`)  
**Storage**: PostgreSQL table `budget_planner_items` (auto-initialized via `_ensure_schema(conn)`)  
**Testing**: `unittest` (`tests/test_budget_planner.py`, `tests/test_finance_status_ui.py`) + `node --check static/finance-status.js`  
**Target Platform**: Desktop & Mobile web browsers  
**Project Type**: Modular Flask Blueprint + Vanilla JS SPA tab  
**Performance Goals**: Instant client-side Summary Table aggregation and Pending preview  
**Constraints**: Dual auth (`@finance_auth_required`), Fernet encryption on all 6 sensitive fields, server-side enum/numeric/`YYYY-MM` validation, XSS-safe DOM rendering, clickable sorting on both tables  
**Scale/Scope**: 1 new backend blueprint (`modules/budget_planner.py`), UI updates (`static/finance-status.*`), docs (`docs/api.md`), and tests (`tests/test_budget_planner.py`, `tests/test_finance_status_ui.py`)

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — standalone `modules/budget_planner.py` auto-discovered by `app.py`.
- **II. Lightweight Vanilla Frontend**: Pass — pure HTML/CSS/JS matching existing Finance Status Tracker tabs.
- **VI. Documentation Synchronization**: Pass — `docs/api.md` updated in same change.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: Pass — Add/Edit/Delete use `requestConfirmation()` popup.
- **XI. Dashboard Access-Control Classification Check**: Pass — `Login Required: Yes`, protected by `@finance_auth_required` and `@login_required`.
- **XIII. API Versioning Standard**: Pass — all endpoints use `/api/v1/finance/budget-planner`.
- **XIV. Mandatory Type-Aware Table Sorting**: Pass — both Summary Table and Detailed Plan Table support clickable column-header sorting (`▲`/`▼`).

## Project Structure

```text
specs/058-budget-planner-tab/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── budget_planner_api.md
└── checklists/
    └── requirements.md

modules/
└── budget_planner.py       # /api/v1/finance/budget-planner Blueprint (CRUD + Fernet + validation)

static/
├── finance-status.html     # Budget Planner tab, "Planner for" select, Summary & Detailed tables, Add/Edit modal
├── finance-status.css      # Pending > 0 warning/amber & Pending == 0 settled/green badges/styles
└── finance-status.js       # Period options, Summary aggregation, Detailed CRUD, sorting, XSS-safe rendering

docs/
└── api.md                  # Register /api/v1/finance/budget-planner endpoints

tests/
├── test_budget_planner.py      # Auth, Fernet encryption, validation, CRUD tests
└── test_finance_status_ui.py   # Budget Planner UI & JS assertions
```

## Complexity Tracking

No constitution violations or architectural complexity additions.
