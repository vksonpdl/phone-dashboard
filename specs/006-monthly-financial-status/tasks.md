---

description: "Task list for Monthly Financial Status Tracker API implementation"
---

# Tasks: Monthly Financial Status Tracker API

**Input**: Design documents from `/specs/006-monthly-financial-status/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/financial-status-api.md`, `quickstart.md`

**Tests**: Unit tests in `tests/test_financial_status.py` are included per `plan.md` to verify batch `POST`, `GET`, `PUT`, `DELETE`, `lookups`, and `503` fallback behavior.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each slice, followed by mandatory Documentation Synchronization per Constitution Principle VI.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the Blueprint module and test file skeletons

- [X] T001 Create `modules/financial_status.py` with `bp = Blueprint("financial_status", __name__, url_prefix="/api/v1/financial-status")` and constants for the 6 `type_of_fund` seed values (`Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, `Fixed`) and 12 `asset_class_type` seed values (`Kunhimangalam Service Bank`, `Madai Service Bank`, `HDFC`, `SBI`, `Mutual Fund`, `Kuri`, `Stock`, `SVG`, `Physical Gold`, `NPS`, `Provident Fund`, `Credit Card`)
- [X] T002 [P] Create `tests/test_financial_status.py` with Flask test client setup and mocked PostgreSQL connection/cursor helpers

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database configuration, lazy schema initialization/seeding, and shared validation helpers

**⚠️ CRITICAL**: Must complete before any user story endpoints are implemented

- [X] T003 Implement PostgreSQL DSN resolution (`SPRING_DATASOURCE_SAVIGS_URL` with `jdbc:postgresql://` -> `postgresql://` normalization, `SPRING_DATASOURCE_USERNAME`, `SPRING_DATASOURCE_PASSWORD`, optional `DATABASE_URL` fallback) and `DatabaseUnavailableError` (`503 Service Unavailable`) in `modules/financial_status.py`
- [X] T004 Implement lazy, idempotent schema initialization (`type_of_fund`, `asset_class_type`, `financial_status` with `uq_financial_status_period_fund_asset` on `(year_month, type_of_fund_id, asset_class_type_id)`) and lookup seeding (`INSERT ... ON CONFLICT (name) DO NOTHING`) in `modules/financial_status.py`
- [X] T005 Implement shared validation helpers (`yearMonth` matching `^\d{4}-(0[1-9]|1[0-2])$`, `typeOfFund` and `assetClassType` lookup resolution, `financialStatus` signed 64-bit integer `-9223372036854775808` to `9223372036854775807` rejecting `bool`/`float`/`str`/`None`) and record JSON serializer in `modules/financial_status.py`

**Checkpoint**: Database connection, lazy schema/seeding, and validation helpers ready

---

## Phase 3: User Story 1 - Record Monthly Financial Snapshots (Priority: P1) 🎯 MVP

**Goal**: Support atomic, list-only batch creation of monthly financial snapshots via `POST /api/v1/financial-status`

**Independent Test**: Submitting a non-empty JSON array creates all records atomically (`201`); invalid payloads (`400`), in-batch or DB duplicates (`409`), and unreachable DB (`503`) leave zero partial writes

- [X] T006 [US1] Implement `POST /api/v1/financial-status` requiring a non-empty JSON list (`len >= 1`), rejecting non-list or empty payloads (`400`), detecting in-batch duplicate `(yearMonth, typeOfFund, assetClassType)` tuples (`409`), and inserting all records in a single atomic transaction (`201 Created`, rolling back on `UniqueViolation` -> `409 Conflict`, `503` on DB unavailable) in `modules/financial_status.py`
- [X] T007 [P] [US1] Add unit tests for `POST /api/v1/financial-status` covering valid batch (positive, zero, negative balances), empty/non-list `400`, invalid `yearMonth`/`financialStatus`/lookup `400`, in-batch duplicate `409`, DB conflict rollback `409`, and DB unavailable `503` in `tests/test_financial_status.py`

**Checkpoint**: Batch creation MVP is complete and independently testable

---

## Phase 4: User Story 2 - Retrieve & Filter Financial Snapshots (Priority: P2)

**Goal**: Support listing/filtering snapshots, single-record lookup by ID, and listing seeded lookup categories

**Independent Test**: `GET /api/v1/financial-status` returns filtered records (`200`), `GET /api/v1/financial-status/<id>` returns `200` or `404`, and `GET /api/v1/financial-status/lookups` returns all 6 fund types and 12 asset classes

- [X] T008 [US2] Implement `GET /api/v1/financial-status` (optional filters `yearMonth`, `typeOfFund`, `assetClassType` with `yearMonth` format check), `GET /api/v1/financial-status/<int:record_id>` (`200` / `404`), and `GET /api/v1/financial-status/lookups` (`200`) in `modules/financial_status.py`
- [X] T009 [P] [US2] Add unit tests for `GET /api/v1/financial-status` (unfiltered & filtered), `GET /api/v1/financial-status/<id>` (`200` & `404`), and `GET /api/v1/financial-status/lookups` in `tests/test_financial_status.py`

**Checkpoint**: Retrieval and lookup endpoints are complete and independently testable

---

## Phase 5: User Story 3 - Update & Delete Financial Snapshots (Priority: P3)

**Goal**: Support updating existing snapshots (preserving `created_date_time`, refreshing `last_updated_time`) and deleting snapshots by ID

**Independent Test**: `PUT /api/v1/financial-status/<id>` updates balance and `lastUpdatedTime` while preserving `createdDateTime` (`200`, `400`, `404`, `409`); `DELETE /api/v1/financial-status/<id>` removes the record (`200`, `404`)

- [X] T010 [US3] Implement `PUT /api/v1/financial-status/<int:record_id>` (validate fields, preserve `created_date_time`, refresh `last_updated_time` to `CURRENT_TIMESTAMP`, handle `400`/`404`/`409`/`503`) and `DELETE /api/v1/financial-status/<int:record_id>` (`200` / `404` / `503`) in `modules/financial_status.py`
- [X] T011 [P] [US3] Add unit tests for `PUT /api/v1/financial-status/<id>` (balance update, timestamp preservation, `404`, `409` conflict) and `DELETE /api/v1/financial-status/<id>` (`200`, `404`) in `tests/test_financial_status.py`

**Checkpoint**: All CRUD and lookup endpoints are complete and independently testable

---

## Phase 6: Polish, Documentation Synchronization & Validation

**Purpose**: Synchronize project documentation per Constitution Principle VI and run final verification

- [X] T012 [P] Update `README.md` with Financial Status Tracker capability, `psycopg[binary]` prerequisite, and PostgreSQL environment variables (`SPRING_DATASOURCE_SAVIGS_URL`, `SPRING_DATASOURCE_USERNAME`, `SPRING_DATASOURCE_PASSWORD`)
- [X] T013 [P] Update `docs/features.md` and `docs/api.md` with Financial Status Tracker behavior, `503` fallback, `/api/v1/financial-status` endpoints, and PostgreSQL configuration
- [X] T014 [P] Update `docs/contributing.md` repository layout (`modules/financial_status.py`, `tests/test_financial_status.py`) and verify the Documentation Synchronization checklist
- [ ] T015 Run `python -m unittest discover -s tests` and validate against `specs/006-monthly-financial-status/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Starts immediately (`T001`, `T002` in parallel)
- **Foundational (Phase 2)**: `T003` → `T004` → `T005` (blocks all user stories)
- **User Stories (Phase 3–5)**: Sequential on `modules/financial_status.py` (`T006` → `T008` → `T010`), with unit test tasks (`T007`, `T009`, `T011`) parallelizable in `tests/test_financial_status.py`
- **Polish & Docs (Phase 6)**: `T012`, `T013`, `T014` run in parallel after `T010`, followed by `T015`

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) + Phase 2 (Foundational)
2. Complete Phase 3 (User Story 1 — atomic batch `POST /api/v1/financial-status` + tests)
3. Validate batch creation independently before adding `GET` (US2) and `PUT`/`DELETE` (US3)
