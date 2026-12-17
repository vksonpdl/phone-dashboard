# Implementation Plan: Remove Fixed Fund-Type & Startup Migration

**Branch**: `014-remove-fixed-fund-type` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/014-remove-fixed-fund-type/spec.md)

**Input**: Feature specification from `/specs/014-remove-fixed-fund-type/spec.md`

## Summary

Remove `Fixed` from `TYPE_OF_FUND_SEEDS` in `modules/financial_status.py` (leaving 5 active fund types), create an idempotent startup migration script in `migrations/migrate_fixed_to_emergency_fund.py` that atomically reassociates/merges `Fixed` snapshots into `Emergency Fund` and deletes `Fixed` from `type_of_fund`, and invoke it gracefully at startup in `app.py`.

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: Existing `flask`, `psycopg[binary]`  
**Storage**: PostgreSQL (`type_of_fund`, `financial_status`)  
**Testing**: `unittest` (`tests/test_migrations.py`, `tests/test_financial_status.py`)  
**Target Platform**: Mobile & Desktop  
**Project Type**: Modular Flask app (`app.py`, `modules/`, `migrations/`)  
**Constraints**: Idempotent, atomic, graceful DB-unavailable handling; update docs per Constitution Principle VI  

## Constitution Check

- **I–V**: PASS — Reuses existing DB connection/error helpers, zero new dependencies.
- **VI. Documentation Synchronization**: PASS — `docs/features.md`, `docs/api.md`, and `docs/contributing.md` updated.

## Project Structure

```text
migrations/
├── __init__.py
└── migrate_fixed_to_emergency_fund.py  # Atomic, idempotent Fixed -> Emergency Fund migration
app.py                                  # Invokes run_migration() at startup
modules/
└── financial_status.py                 # Remove "Fixed" from TYPE_OF_FUND_SEEDS (5 fund types)
tests/
├── test_migrations.py                  # Unit tests for migration, collision merge, idempotency, DB unavailable
└── test_financial_status.py            # Update expected typeOfFund count (6 -> 5)
docs/
├── features.md                         # Update fund type list
├── api.md                              # Update lookup count (6 -> 5)
└── contributing.md                     # Add migrations/ and test_migrations.py to layout
```

## Complexity Tracking

No constitution violations; no complexity exceptions required.
