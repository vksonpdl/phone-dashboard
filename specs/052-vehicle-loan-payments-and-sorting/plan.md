# Implementation Plan: Loan Payment History & Universal Table Sorting

**Branch**: `052-vehicle-loan-payments-and-sorting` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/052-vehicle-loan-payments-and-sorting/spec.md`

## Summary

Add **Loan Payment History** to the Vehicle Loan tab (`modules/vehicle_loan.py`, `static/finance-status.html`, `static/finance-status.js`) with `vehicle_loan_payments` PostgreSQL storage, Fernet encryption at rest on `emi_amount`, `interest_payment`, `principal_payment`, and `notes`, secured `GET`/`POST /api/v1/finance/vehicle-loan/payments` endpoints, an **Add Loan Payment Details** button (to the left of Refresh) opening a pre-filled pop-up modal, and a sortable **Loan Payment History** table directly below Loan Summary (default `paymentDate` ascending). Roll out the existing `sortRows` / `updateSortIndicators` (`th.sortable`, `▲`/`▼`) mechanism to **Gold Purchase Details** and **Records for Selected Period**, update `docs/api.md`, and amend `.specify/memory/constitution.md` (v1.9.0) with Principle **XIV. Mandatory Type-Aware Table Sorting**.

## Technical Context

**Language/Version**: Python 3.x (3.15), Vanilla JavaScript (ES6+), HTML5, CSS3  
**Primary Dependencies**: Flask, Flask-Login, Flask-WTF, `cryptography.fernet`, `psycopg` (existing repo dependencies only)  
**Storage**: PostgreSQL (`vehicle_loan_payments` table, auto-initialized in `modules/vehicle_loan.py`)  
**Testing**: Python `unittest` (`tests.test_vehicle_loan`, `tests.test_finance_status_ui`, `tests.test_finance_auth`)  
**Target Platform**: Termux/Android & Windows (desktop & mobile browsers)  
**Project Type**: Modular Flask web application  
**Performance Goals**: Sub-millisecond client-side sorting; single-row encrypted SQL insert/select  
**Constraints**: Zero new dependencies (Constitution IV); reuse `setupModalDialog`, `sortRows`, `updateSortIndicators`, `encrypt_value`/`decrypt_value`, and `@finance_auth_required`  
**Scale/Scope**: Touches `modules/vehicle_loan.py`, `static/finance-status.html`, `static/finance-status.js`, `docs/api.md`, `.specify/memory/constitution.md`, `tests/test_vehicle_loan.py`, `tests/test_finance_status_ui.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: PASS — Payment routes live inside `modules/vehicle_loan.py`.
- **II. Lightweight Vanilla Frontend**: PASS — Reuses `setupModalDialog`, `sortRows`, and `updateSortIndicators`.
- **IV. Minimalist Dependency Policy**: PASS — Zero new dependencies.
- **VI. Documentation Synchronization**: PASS — Updates `docs/api.md`.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — `requestConfirmation(...)` wired to payment creation.
- **XI. Dashboard Access-Control Classification Check**: PASS — `Login Required: Yes`; `@finance_auth_required` enforced.
- **XIII. API Versioning Standard**: PASS — Uses `/api/v1/finance/vehicle-loan/payments`.

## Project Structure

```text
specs/052-vehicle-loan-payments-and-sorting/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── vehicle-loan-payments-api.md
└── tasks.md
```

**Structure Decision**: Extend `modules/vehicle_loan.py`, `static/finance-status.html`, `static/finance-status.js`, `docs/api.md`, `.specify/memory/constitution.md`, and `tests/`.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
