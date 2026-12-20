# Implementation Plan: Gold Purchase Auto-Calculated Weight

**Branch**: `042-gold-weight-auto-calc` | **Date**: 2026-12-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/042-gold-weight-auto-calc/spec.md`

## Summary

Remove manual Weight (g) entry from the Add Gold Purchase form on the Gold Purchase tab of the Finance Status Tracker, replace it with a live read-only calculated preview (`purchaseAmount / goldRate` formatted to 4 decimal places), enforce strict positive numeric validation (`> 0`) on both frontend and backend, and authoritatively compute `weight_grams = round(purchase_amount / gold_rate_per_gram, 4)` on the server during both creation and update under `/api/v1/finance/gold-purchase/*`.

## Technical Context

**Language/Version**: Python 3.x (3.15 in current dev environment), Vanilla JavaScript (ES6+), HTML5, CSS3  
**Primary Dependencies**: Flask, Flask-Login, Flask-WTF (CSRFProtect), psycopg2 / PostgreSQL (stdlib + existing repo dependencies only)  
**Storage**: PostgreSQL (`gold_purchase_entries` table, existing `weight_grams NUMERIC(12, 4)` column — no schema migration needed)  
**Testing**: Python `unittest` (`tests.test_gold_purchase`, `tests.test_finance_status_ui`, `tests.test_finance_auth`)  
**Target Platform**: Linux/Termux on Android & Windows dev environment  
**Project Type**: Modular Flask web application (`app.py`, `modules/*.py`, `static/*`)  
**Performance Goals**: Instantaneous (<16ms) client-side preview calculation on `input` events; standard single-row SQL insert/update latency  
**Constraints**: Zero new third-party dependencies (Constitution IV); keep `/api/v1/finance/*` authentication (`@finance_auth_required`) and confirmation modal (`confirmAction`) intact (Constitution VIII, XI, XIII)  
**Scale/Scope**: Single-user personal finance tracker; touches 3 application files (`modules/gold_purchase.py`, `static/finance-status.html`, `static/finance-status.js`), `static/style.css` (optional minor styling for preview text), `docs/api.md`, and 2 test files (`tests/test_gold_purchase.py`, `tests/test_finance_status_ui.py`)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: PASS — Changes stay within `modules/gold_purchase.py` blueprint.
- **II. Lightweight Vanilla Frontend**: PASS — Uses plain HTML, CSS, and vanilla JS in `static/finance-status.html` and `static/finance-status.js`.
- **III. Robust Error Resilience & Fallbacks**: PASS — Division-by-zero and non-numeric inputs are guarded on both client and server, returning clean HTTP 400 JSON errors.
- **IV. Minimalist Dependency Policy**: PASS — No new dependencies introduced.
- **V. Simplicity & Maintainability**: PASS — Simplifies existing `_validate_entry_payload` and form logic rather than adding abstractions.
- **VI. Documentation Synchronization**: PASS — Will review and update `docs/api.md` if payload documentation for `/api/v1/finance/gold-purchase/entries` notes `weightGrams` as server-computed.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — `confirmAction(...)` remains wired to Add Purchase and inline Save actions.
- **XI. Dashboard Access-Control Classification Check**: PASS — Declared `Login Required: Yes`; `@finance_auth_required` and CSRF protection remain enforced.
- **XIII. API Versioning Standard**: PASS — Uses existing `/api/v1/finance/gold-purchase/entries` routes.

## Project Structure

### Documentation (this feature)

```text
specs/042-gold-weight-auto-calc/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── gold-purchase-api.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
└── gold_purchase.py         # Authoritative weight_grams calculation & validation

static/
├── finance-status.html      # Replace editable weight input with read-only preview
├── finance-status.js        # Live preview calculation, validation, payload without weightGrams
└── style.css                # Styling for read-only weight preview (respecting light/dark theme)

docs/
└── api.md                   # Document server-computed weightGrams on gold purchase endpoints

tests/
├── test_gold_purchase.py    # Backend authoritative calculation & validation tests
└── test_finance_status_ui.py # Frontend HTML/JS assertions for removed input & live preview
```

**Structure Decision**: Direct in-place updates to the existing modular Flask blueprint (`modules/gold_purchase.py`), vanilla SPA (`static/finance-status.html`, `static/finance-status.js`, `static/style.css`), API docs (`docs/api.md`), and existing `unittest` suites.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
