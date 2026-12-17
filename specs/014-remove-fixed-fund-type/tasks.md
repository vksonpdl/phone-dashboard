---

description: "Task list for Remove Fixed Fund-Type & Startup Migration implementation"
---

# Tasks: Remove Fixed Fund-Type & Startup Migration

**Input**: Design documents from `/specs/014-remove-fixed-fund-type/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/startup-migration.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Include exact file paths in descriptions

---

## Phase 1: Setup & User Story 1 - Startup Migration (`Fixed` → `Emergency Fund`) (Priority: P1) 🎯 MVP

**Goal**: Create an atomic, idempotent startup migration script in `migrations/` and invoke it gracefully during `app.py` startup

**Independent Test**: Running `run_migration()` against a DB with `Fixed` records reassociates/merges them into `Emergency Fund`, deletes `Fixed` from `type_of_fund`, is idempotent on repeat runs, and skips gracefully when DB is unconfigured/unreachable

- [X] T001 [US1] Create `migrations/__init__.py` and `migrations/migrate_fixed_to_emergency_fund.py` implementing atomic, idempotent `run_migration()` (ensuring `Emergency Fund` exists, merging any `(year_month, asset_class_type_id)` collisions, reassociating remaining `Fixed` rows to `Emergency Fund`, deleting `Fixed` from `type_of_fund`, and catching `DatabaseUnavailableError` gracefully)
- [X] T002 [US1] Invoke `run_migration()` during application startup in `app.py`
- [X] T003 [P] [US1] Create `tests/test_migrations.py` with unit tests covering `Fixed` → `Emergency Fund` reassociation, collision merge, idempotency when `Fixed` is absent, and graceful handling when DB is unavailable

---

## Phase 2: User Story 2 - Enforce Updated 5 Fund-Type List (Priority: P2)

**Goal**: Remove `Fixed` from `TYPE_OF_FUND_SEEDS` so lookups return the 5 active fund types and `Fixed` submissions are rejected

**Independent Test**: `GET /api/v1/financial-status/lookups` returns 5 fund types without `Fixed`; `POST`/`PUT` with `Fixed` returns `400 Bad Request`

- [X] T004 [US2] Remove `"Fixed"` from `TYPE_OF_FUND_SEEDS` in `modules/financial_status.py` (leaving `Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`)
- [X] T005 [P] [US2] Update `tests/test_financial_status.py` to assert `len(typeOfFund) == 5` and add a test confirming `"Fixed"` is rejected with `400`

---

## Phase 3: Polish & Documentation Synchronization

**Purpose**: Synchronize project documentation per Constitution Principle VI and validate

- [X] T006 [P] Update `docs/features.md` and `docs/api.md` to reflect the 5 active `Type of Fund` categories (`Fixed` removed)
- [X] T007 [P] Update `docs/contributing.md` repository layout to include `migrations/` (`migrate_fixed_to_emergency_fund.py`) and `tests/test_migrations.py`
- [ ] T008 Run `python -m unittest discover -s tests` and validate against `specs/014-remove-fixed-fund-type/quickstart.md`
