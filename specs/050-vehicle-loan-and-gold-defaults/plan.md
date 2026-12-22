# Implementation Plan: Vehicle Loan Tab & Gold Modal Defaults

**Branch**: `050-vehicle-loan-and-gold-defaults` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/050-vehicle-loan-and-gold-defaults/spec.md`

## Summary

Add a new **Vehicle Loan** tab (`#tab-vehicle-loan`) to the Finance Status Tracker (`static/finance-status.html`, `static/finance-status.js`, `static/finance-status.css`), backed by a new `modules/vehicle_loan.py` Flask blueprint (`GET` and `PUT`/`POST` at `/api/v1/finance/vehicle-loan`, with no `DELETE` route), protected by `@finance_auth_required`, storing singleton loan details in `vehicle_loan_details` with Fernet encryption at rest on `borrower_name`, `loan_account_no`, `branch_ifsc`, `sanction_amount`, and `monthly_emi`. Additionally, update the **Add Gold Purchase** modal in `static/finance-status.js` to pre-fill **Purchase Date** with today's local date (`YYYY-MM-DD`) and **Purchase Amount** with `12000` on open/reset, triggering live Weight (g) preview calculation.

## Technical Context

**Language/Version**: Python 3.x (3.15 in dev environment), Vanilla JavaScript (ES6+), HTML5, CSS3  
**Primary Dependencies**: Flask, Flask-Login, Flask-WTF, `cryptography.fernet`, `psycopg` (existing repo dependencies only)  
**Storage**: PostgreSQL (`vehicle_loan_details` table, auto-initialized on connection/startup)  
**Testing**: Python `unittest` (`tests.test_vehicle_loan`, `tests.test_finance_status_ui`, `tests.test_finance_auth`)  
**Target Platform**: Termux/Android & Windows (desktop & mobile browsers)  
**Project Type**: Modular Flask web application (`app.py`, `modules/*.py`, `static/*`)  
**Performance Goals**: Instantaneous modal interactions; single-row upsert latency  
**Constraints**: Zero new dependencies (Constitution IV); no Delete UI or API endpoint for Vehicle Loan; `@finance_auth_required` + `requestConfirmation` + `docs/api.md` update (Constitution VI, VIII, XI, XIII)  
**Scale/Scope**: Touches `modules/vehicle_loan.py`, `static/finance-status.html`, `static/finance-status.js`, `docs/api.md`, `tests/test_vehicle_loan.py`, and `tests/test_finance_status_ui.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: PASS — `modules/vehicle_loan.py` is auto-discovered by `app.py` and auto-exempted from global CSRF by `modules/auth.py` so `@finance_auth_required` handles Bearer + CSRF.
- **II. Lightweight Vanilla Frontend**: PASS — Plain HTML/CSS/JS reusing `.modal-backdrop`, `.creation-modal-dialog`, and `setupModalDialog`.
- **IV. Minimalist Dependency Policy**: PASS — Zero new dependencies.
- **VI. Documentation Synchronization**: PASS — Updates `docs/api.md` with `/api/v1/finance/vehicle-loan`.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — `requestConfirmation(...)` is wired to Vehicle Loan Edit modal Save.
- **XI. Dashboard Access-Control Classification Check**: PASS — `Login Required: Yes`; `@finance_auth_required` enforced on `/api/v1/finance/vehicle-loan`.
- **XIII. API Versioning Standard**: PASS — Uses `/api/v1/finance/vehicle-loan`.

## Project Structure

### Documentation (this feature)

```text
specs/050-vehicle-loan-and-gold-defaults/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── vehicle-loan-api.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
└── vehicle_loan.py          # Blueprint (/api/v1/finance/vehicle-loan), schema init, Fernet encryption, validation

static/
├── finance-status.html      # Vehicle Loan tab button, Loan Summary Table, Edit modal (#vehicle-loan-modal)
└── finance-status.js        # Vehicle Loan tab loader/editor + Gold modal default date (today) & amount (12000)

docs/
└── api.md                   # Inventory entries for GET and PUT/POST /api/v1/finance/vehicle-loan

tests/
├── test_vehicle_loan.py     # Auth (401/Bearer), encrypted DB storage, decrypted JSON, no DELETE (405), DecryptionError 500
└── test_finance_status_ui.py # Vehicle Loan tab/10 fields/no-delete assertions + Gold modal defaults assertions
```

**Structure Decision**: New modular blueprint `modules/vehicle_loan.py` + frontend integration in `static/finance-status.*` + `docs/api.md` + `tests/`.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
