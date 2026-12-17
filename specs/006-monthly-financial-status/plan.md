# Implementation Plan: Monthly Financial Status Tracker API

**Branch**: `006-monthly-financial-status` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/006-monthly-financial-status/spec.md)

**Input**: Feature specification from `/specs/006-monthly-financial-status/spec.md`

## Summary

Implement the Monthly Financial Status Tracker as a standalone Flask Blueprint (`modules/financial_status.py`) auto-discovered by `app.py`, backed by PostgreSQL using `psycopg`. The API exposes `/api/v1/financial-status` for atomic all-or-nothing batch creation (list-only `POST`), filtered retrieval (`GET`), single-record lookup (`GET`), update (`PUT`), deletion (`DELETE`), and seeded lookup listing (`GET /lookups`), while handling missing DB configuration or unreachable PostgreSQL gracefully per request (`503 Service Unavailable`) so the rest of Phone Dashboard remains operational.

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: `flask`, `psycopg[binary]` (PostgreSQL DB-API 2.0 driver; see Complexity Tracking)  
**Storage**: PostgreSQL (`financial_status`, `type_of_fund`, `asset_class_type` tables) configured via `SPRING_DATASOURCE_SAVIGS_URL`, `SPRING_DATASOURCE_USERNAME`, `SPRING_DATASOURCE_PASSWORD`  
**Testing**: `unittest` (`tests/test_financial_status.py` using Flask test client and mocked DB connections)  
**Target Platform**: Linux / Android (Termux) / Windows local server  
**Project Type**: Modular Flask web application (`app.py` + `modules/*.py` Blueprints)  
**Performance Goals**: Single-transaction batch inserts and indexed lookup/filter queries  
**Constraints**: API-only scope (no UI changes in `static/`); must not fail `app.py` startup if DB is unconfigured or offline (`FR-011`); must update project documentation (`README.md`, `docs/*.md`) per Constitution Principle VI  
**Scale/Scope**: 1 new Blueprint (`modules/financial_status.py`), 1 test module (`tests/test_financial_status.py`), 3 PostgreSQL tables (6 fund types, 12 asset classes), 6 REST endpoints

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: PASS — Implemented as a standalone Blueprint (`bp`) in `modules/financial_status.py`, auto-discovered by `app.py`.
- **II. Lightweight Vanilla Frontend**: PASS — API-only scope; no frontend build tools or UI changes.
- **III. Robust Error Resilience & Fallbacks**: PASS — Lazy DB initialization and per-request exception handling return `503` JSON errors without crashing `app.py` startup (`FR-011`).
- **IV. Minimalist Dependency Policy**: JUSTIFIED EXCEPTION — Python's standard library has no PostgreSQL driver. Adding `psycopg[binary]` (lightweight DB-API 2.0 driver, no heavy ORM) is explicitly justified in Complexity Tracking below because PostgreSQL storage was requested.
- **V. Simplicity & Maintainability**: PASS — Direct parameterized SQL without ORM bloat, concise validation helpers, no unrelated file modifications.
- **VI. Documentation Synchronization**: PASS — Implementation tasks will include reviewing and updating `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md`.

*Post-Design Re-Check*: All 6 principles satisfied; PostgreSQL driver exception documented below.

## Project Structure

### Documentation (this feature)

```text
specs/006-monthly-financial-status/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/
│   └── financial-status-api.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
app.py                         # Existing Flask app (auto-discovers modules/financial_status.py)
modules/
└── financial_status.py        # New Blueprint (/api/v1/financial-status) + PostgreSQL schema/seed + CRUD
tests/
└── test_financial_status.py   # Unit tests for batch POST, GET, PUT, DELETE, lookups, and 503 fallback
README.md                      # Updated capabilities & env vars (Constitution Principle VI)
docs/
├── features.md                # Updated with Financial Status Tracker capability
├── api.md                     # Updated with /api/v1/financial-status endpoints & env vars
└── contributing.md            # Reviewed for any layout/test updates
```

**Structure Decision**: Place all Financial Status backend logic in `modules/financial_status.py` and tests in `tests/test_financial_status.py`, matching the existing `modules/` + `tests/` structure.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Adding `psycopg[binary]` (Constitution Principle IV) | Python's standard library has no PostgreSQL client, and the feature requires PostgreSQL (`SPRING_DATASOURCE_SAVIGS_URL`) | `sqlite3` (stdlib) does not connect to PostgreSQL; raw socket protocol implementation is error-prone; `SQLAlchemy` was rejected as overly heavy |
