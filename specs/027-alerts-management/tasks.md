---

description: "Task list for Alerts Management"
---

# Tasks: Alerts Management

**Input**: Design documents from `/specs/027-alerts-management/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/027-alerts-management/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/027-alerts-management/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/027-alerts-management/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/027-alerts-management/data-model.md), [alerts-api.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/027-alerts-management/contracts/alerts-api.md)

**Tests**: Unit tests are included per `SC-001`–`SC-003` and `plan.md` (`tests/test_alerts.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Backend modules: `modules/` at repository root
- Frontend assets: `static/` at repository root
- Tests: `tests/` at repository root
- Documentation: `docs/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize `modules/alerts.py` Blueprint skeleton

- [X] T001 Create `modules/alerts.py` Flask Blueprint (`bp = Blueprint("alerts", __name__, url_prefix="/api/alerts")`) reusing `modules.financial_status` connection and error classes in `modules/alerts.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database schema initialization and authentication guard

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Implement thread-safe lazy `_ensure_schema(conn)` creating `alerts` (`id BIGSERIAL PRIMARY KEY`, `alert_type VARCHAR(10) NOT NULL CHECK (alert_type IN ('INFO', 'WARN', 'ERROR'))`, `alert_message TEXT NOT NULL`, `created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP`) and `idx_alerts_created_at` in `modules/alerts.py`
- [X] T003 Implement `require_alerts_auth` decorator supporting both Google OAuth session (`session.get("user_email")`) and `X-API-Key` header (`API_KEY` env var) in `modules/alerts.py`

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - View, Sort, and Paginate Alerts in Patoli MotoHub Dashboard (Priority: P1) 🎯 MVP

**Goal**: Display alerts in a new **Alerts** tab under **Patoli MotoHub-dashboard** with server-side sorting (`created_at desc` default), interactive column sorting resetting to page 1, pagination controls, color-coded `INFO`/`WARN`/`ERROR` badges, preserved multi-line messages, Dark/Light mode support, and empty state.

**Independent Test**: Query `GET /api/alerts` with default/custom sort and pagination parameters and verify the **Alerts** tab renders sorted rows, badges, multi-line messages, pagination controls, Dark/Light theme, and `"No alerts found"` empty state.

### Implementation for User Story 1

- [X] T004 [US1] Implement `GET /api/alerts` with allowlisted `sort_by` (`created_at`, `alert_type`, `alert_message`, default `created_at`), `sort_order` (`asc`/`desc`, default `desc`), `page` (default `1`), `page_size`/`limit` (default `10`, range `1..100`), returning `alerts`, `total_count`, `page`, `page_size`, `total_pages` in `modules/alerts.py`
- [X] T005 [P] [US1] Add `[data-theme="light"]` CSS variables, severity badge classes (`.badge-info`, `.badge-warn`, `.badge-error`), multi-line message formatting (`white-space: pre-wrap`), sortable header indicators, pagination bar, and confirmation modal styles in `static/style.css`
- [X] T006 [US1] Add header Dark/Light mode toggle (`localStorage` persisted) and **Alerts** tab (`<section id="tab-alerts">`) with 3-column sortable table, sort indicators, page-1 reset on sort/page-size change, pagination controls (`Previous`/`Next`, `"Page X of Y"`, total count, page size `10`/`25`/`50`), and `"No alerts found"` empty state in `static/index.html`
- [X] T007 [P] [US1] Add unit tests for `GET /api/alerts` sorting, pagination, invalid query params (`400`), and **Alerts** tab UI markup in `tests/test_alerts.py`

**Checkpoint**: User Story 1 is fully functional and independently testable (MVP ready)

---

## Phase 4: User Story 2 - Create Alerts via Authenticated Service Interface (Priority: P2)

**Goal**: Allow authenticated callers (session or `X-API-Key`) to create validated `INFO`, `WARN`, or `ERROR` alerts via `POST /api/alerts`.

**Independent Test**: Submit valid and invalid payloads to `POST /api/alerts` under authenticated and unauthenticated contexts and verify `201`, `400`, and `401` responses.

### Implementation for User Story 2

- [X] T008 [US2] Implement `POST /api/alerts` validating `alert_type` in `('INFO', 'WARN', 'ERROR')` and non-empty `alert_message`, inserting into `alerts`, and returning `201` with the created alert in `modules/alerts.py`
- [X] T009 [P] [US2] Add unit tests for `POST /api/alerts` creation, invalid `alert_type` / empty `alert_message` rejection (`400`), and session / `X-API-Key` auth enforcement (`401`) in `tests/test_alerts.py`

**Checkpoint**: User Stories 1 and 2 work independently

---

## Phase 5: User Story 3 - Delete Individual Alerts and Clear All Alerts with Confirmation (Priority: P3)

**Goal**: Support deleting an individual alert (`DELETE /api/alerts/<id>`) and clearing all alerts (`DELETE /api/alerts`) from both API and UI with mandatory **Confirm / Cancel** popups (Constitution Principle VIII).

**Independent Test**: Click **Delete** on a row and **Clear All**, verify **Cancel** aborts without changes and **Confirm** executes deletion and updates pagination/empty state; verify `DELETE /api/alerts/<id>` returns `404` for missing IDs.

### Implementation for User Story 3

- [X] T010 [US3] Implement `DELETE /api/alerts/<int:alert_id>` (`404` when missing) and `DELETE /api/alerts` (clear all rows) in `modules/alerts.py`
- [X] T011 [US3] Add row **Delete** button, top **Clear All** button (disabled when alerts list is empty), and **Confirm / Cancel** confirmation popup modal wired to `DELETE /api/alerts/<id>` and `DELETE /api/alerts` in `static/index.html`
- [X] T012 [P] [US3] Add unit tests for `DELETE /api/alerts/<id>` (success and `404` not found) and `DELETE /api/alerts` in `tests/test_alerts.py`

**Checkpoint**: All user stories are independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T013 [P] Document `/api/alerts`, `alerts` PostgreSQL table, `API_KEY` header auth, and **Alerts** tab in `docs/features.md`, `docs/api.md`, and `docs/contributing.md`
- [X] T014 Run `python -m unittest tests.test_alerts -v` and verify all tests pass

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Starts immediately (`T001`)
- **Foundational (Phase 2)**: Depends on `T001` (`T002`, `T003`) — blocks US1, US2, US3
- **User Story 1 (Phase 3)**: Depends on Phase 2 (`T004`, `T005`, `T006`, `T007`)
- **User Story 2 (Phase 4)**: Depends on Phase 2 (`T008`, `T009`)
- **User Story 3 (Phase 5)**: Depends on Phase 2 and US1 UI (`T010`, `T011`, `T012`)
- **Polish (Phase 6)**: Depends on Phases 3–5 (`T013`, `T014`)
