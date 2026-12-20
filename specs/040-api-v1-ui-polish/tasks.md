---

description: "Task list for API v1 Standardization, Header Polish & Dashboard Summary"
---

# Tasks: API v1 Standardization, Header Polish & Dashboard Summary

**Input**: Design documents from `/specs/040-api-v1-ui-polish/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/040-api-v1-ui-polish/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/040-api-v1-ui-polish/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/040-api-v1-ui-polish/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/040-api-v1-ui-polish/data-model.md), [api-v1-inventory.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/040-api-v1-ui-polish/contracts/api-v1-inventory.md)

**Tests**: Updated unit tests across `tests/test_alerts.py`, `tests/test_finance_auth.py`, `tests/test_system_info.py`, and `tests/test_telegram_bot.py`.

**Organization**: Tasks are grouped by user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Standardize All API Endpoints Under `/api/v1/` (Priority: P1) 🎯 MVP

**Goal**: Migrate all unversioned API blueprints, internal callers, frontend `fetch()` calls, and unit tests to `/api/v1/` while preserving Public vs. Secured access-control rules.

**Independent Test**: Verify zero unversioned `/api/` routes or callers remain and all unit tests pass against `/api/v1/*`.

### Implementation

- [X] T001 [P] [US1] Update blueprint `url_prefix` to `/api/v1/...` in `modules/system_info.py`, `modules/wifi.py`, `modules/torrents.py` (including file download `url`), `modules/telegram_bot.py`, and `modules/alerts.py`
- [X] T002 [P] [US1] Update default `ALERTS_API_URL` and docstrings/logs from `/api/alerts` to `/api/v1/alerts` in `modules/battery_monitor.py`
- [X] T003 [US1] Update all frontend `fetch()` calls in `static/index.html` from `/api/...` to `/api/v1/...`
- [X] T004 [P] [US1] Update unit tests in `tests/test_alerts.py`, `tests/test_finance_auth.py`, `tests/test_system_info.py`, and `tests/test_telegram_bot.py` to use `/api/v1/...`

---

## Phase 2: User Story 2 - Complete `/api/v1/` API Inventory & Documentation Audit (Priority: P1)

**Goal**: Document 100% of `/api/v1/` endpoints in `docs/api.md` with HTTP method, path, access tier (`Public` vs. `Secured`), and exact usage locations.

**Independent Test**: Compare registered Flask `/api/v1/` routes against `docs/api.md` and confirm 100% match.

### Implementation

- [X] T005 [P] [US2] Audit and update `docs/api.md` with a complete `/api/v1/` inventory table (HTTP method, path, `Public` vs. `Secured` tier, and usage locations) and update endpoint references in `docs/features.md` and `docs/contributing.md`

---

## Phase 3: User Story 3 - Header Emoji Prefixes & Patoli MotoHub Summary Section (Priority: P2)

**Goal**: Display `🖥️ | Patoli MotoHub` and `💰 | Finance Status Tracker` prefixes across headers and the shared navigation bar, and add a concise top-level summary strip to Patoli MotoHub matching Finance Status Tracker's summary cards.

**Independent Test**: Load `/` and `/finance-status`, verify emoji prefixes in nav and headers, and verify `#moto-summary-cards` populates live health metrics in Light and Dark Mode.

### Implementation

- [X] T006 [US3] Add `🖥️ | Patoli MotoHub` and `💰 | Finance Status Tracker` prefixes to headers/shared nav and add the `#moto-summary-cards` top-level summary section (Server Status, CPU & RAM, Battery, Triggered Alerts via `/api/v1/system` and `/api/v1/alerts`) in `static/index.html`
- [X] T007 [P] [US3] Add `.summary-cards` / `.summary-card` styles matching Finance Status Tracker in `static/style.css`
- [X] T008 [P] [US3] Update `💰 | Finance Status Tracker` in header and shared nav in `static/finance-status.html` and title in `static/login.html`
- [X] T009 [P] [US3] Add assertions for `<emoji> | <Dashboard Name>` prefixes and `#moto-summary-cards` in `tests/test_alerts.py` and `tests/test_finance_auth.py`

---

## Phase 4: User Story 4 - Constitution API Versioning Standard (Priority: P2)

**Goal**: Mandate `/api/v1/...` URL versioning and endpoint inventory documentation in `.specify/memory/constitution.md`.

**Independent Test**: Inspect `.specify/memory/constitution.md` for Principle XIII (**API Versioning Standard**).

### Implementation

- [X] T010 [P] [US4] Amend `.specify/memory/constitution.md` (`1.7.0` to `1.8.0`) to add Principle XIII (**API Versioning Standard**)

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Final audit and test verification

- [X] T011 Verify zero unversioned `/api/` references remain in `modules/`, `static/`, and `tests/`, and run `python -m unittest tests.test_finance_auth tests.test_alerts tests.test_system_info tests.test_prompts tests.test_system_monitor tests.test_battery_monitor -v`

---

## Dependencies & Execution Order

- `T001`, `T002`, `T005`, `T007`, `T008`, `T010` can run in parallel.
- `T003` and `T006` both edit `static/index.html` (apply together or sequentially).
- `T004` and `T009` edit `tests/test_alerts.py` and `tests/test_finance_auth.py` (apply together or sequentially).
- `T011` runs last.
