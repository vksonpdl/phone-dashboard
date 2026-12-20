# Implementation Plan: Gold Purchase Modal & Auto-Calculated Weight

**Branch**: `043-gold-purchase-modal` | **Date**: 2026-12-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/043-gold-purchase-modal/spec.md`

## Summary

Move the inline Add Gold Purchase form out of the Gold Purchase tab into an interactive, responsive pop-up modal (`#gold-add-modal`) triggered by an "Add Gold Purchase" button (`#gold-open-add-modal-btn`) in the Gold Purchase tab action bar, remove the manual Weight (g) input in favor of a live read-only Weight (g) preview (`purchaseAmount / goldRate` formatted to 4 decimal places), validate positive inputs on both frontend and backend, and authoritatively compute `weight_grams = round(purchase_amount / gold_rate, 4)` on the server for both `POST` and `PUT` under `/api/v1/finance/gold-purchase/entries`.

## Technical Context

**Language/Version**: Python 3.x (3.15 in current dev environment), Vanilla JavaScript (ES6+), HTML5, CSS3  
**Primary Dependencies**: Flask, Flask-Login, Flask-WTF (CSRFProtect), psycopg2 / PostgreSQL (stdlib + existing repo dependencies only)  
**Storage**: PostgreSQL (`gold_purchase_entries` table, existing `weight_grams NUMERIC(12, 4)` column — no schema migration needed)  
**Testing**: Python `unittest` (`tests.test_gold_purchase`, `tests.test_finance_status_ui`, `tests.test_finance_auth`)  
**Target Platform**: Linux/Termux on Android & Windows dev environment (desktop & mobile browsers)  
**Project Type**: Modular Flask web application (`app.py`, `modules/*.py`, `static/*`)  
**Performance Goals**: Instantaneous (<16ms) client-side preview updates and modal open/close transitions  
**Constraints**: Zero new third-party dependencies (Constitution IV); keep `/api/v1/finance/*` authentication (`@finance_auth_required`) and confirmation modal (`confirmAction`) intact (Constitution VIII, XI, XIII)  
**Scale/Scope**: Single-user personal finance tracker; touches `modules/gold_purchase.py`, `static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`, `docs/api.md`, `tests/test_gold_purchase.py`, `tests/test_finance_status_ui.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: PASS — Changes stay within `modules/gold_purchase.py`.
- **II. Lightweight Vanilla Frontend**: PASS — Uses plain HTML, CSS (`static/finance-status.css`), and vanilla JS (`static/finance-status.js`), reusing the existing `.modal-backdrop` / `.modal-dialog.card` pattern.
- **III. Robust Error Resilience & Fallbacks**: PASS — Division-by-zero and invalid/non-numeric inputs are guarded on both client and server, returning HTTP 400 JSON errors.
- **IV. Minimalist Dependency Policy**: PASS — No new dependencies introduced.
- **V. Simplicity & Maintainability**: PASS — Reuses existing modal CSS/JS patterns and simplifies `_validate_entry_payload`.
- **VI. Documentation Synchronization**: PASS — Updates `docs/api.md` to note server-computed `weightGrams`.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — `confirmAction(...)` remains wired to Add Purchase (rendered above `#gold-add-modal` via z-index layering) and inline row Save.
- **XI. Dashboard Access-Control Classification Check**: PASS — Declared `Login Required: Yes`; `@finance_auth_required` and CSRF protection remain enforced.
- **XIII. API Versioning Standard**: PASS — Uses existing `/api/v1/finance/gold-purchase/entries` routes.

## Project Structure

### Documentation (this feature)

```text
specs/043-gold-purchase-modal/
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
├── finance-status.html      # Action-bar "Add Gold Purchase" button + #gold-add-modal dialog (no inline form, no editable weight input)
├── finance-status.css       # Modal sizing/header close button, .gold-weight-preview, mobile responsiveness, z-index layering
└── finance-status.js        # Modal open/close/Escape/backdrop/reset, live weight preview, validation, payload without weightGrams

docs/
└── api.md                   # Document server-computed weightGrams on gold purchase endpoints

tests/
├── test_gold_purchase.py    # Backend authoritative calculation & validation tests
└── test_finance_status_ui.py # Frontend HTML/CSS/JS assertions for modal trigger, dismissal, removed weight input, and live preview
```

**Structure Decision**: Direct in-place updates to the existing modular Flask blueprint (`modules/gold_purchase.py`), Finance Status Tracker SPA (`static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`), API docs (`docs/api.md`), and `unittest` suites.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
