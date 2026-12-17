---

description: "Task list for Finance Summary Updater Tab implementation"
---

# Tasks: Finance Summary Updater Tab

**Input**: Design documents from `/specs/015-finance-summary-updater/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-summary-updater.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Global Period Dropdown & Period Records Table (Priority: P1) 🎯 MVP

**Goal**: Rename the second tab to **Finance Summary Updater**, add a global **Period** dropdown (current `YYYY-MM` + distinct recorded months, deduplicated & sorted descending, defaulting to current `YYYY-MM`), and display the Period-scoped **Records Table** (`Type of Fund`, `Asset Class / Type`, `Current Status`, `Actions`) with empty-state handling

**Independent Test**: Opening **Finance Summary Updater** defaults Period to current `YYYY-MM`, lists distinct months descending, loads matching records, and shows empty state when none exist

- [X] T001 [US1] Rename tab button `#tab-btn-add` to `Finance Summary Updater` and replace `#tab-add` markup with global Period dropdown (`#updater-period-select`), Records Table (`#updater-records-body`), and Add New Record form (`#updater-add-form`) in `static/finance-status.html`
- [X] T002 [P] [US1] Add `.action-group` and compact inline edit input styles in `static/finance-status.css`
- [X] T003 [US1] Implement `populateUpdaterPeriods()` (merging `currentYearMonth()` + distinct `yearMonth` values sorted descending, defaulting to current `YYYY-MM`) and `loadUpdaterRecords()` (`GET /api/v1/financial-status?yearMonth=...`) with auto-reload on `#updater-period-select` change and empty-state rendering in `static/finance-status.js`

---

## Phase 2: User Story 2 - Edit & Delete Existing Records (Priority: P2)

**Goal**: Support inline **Edit** (`PUT /api/v1/financial-status/<id>` updating `financialStatus` and `last_updated_time`) and **Delete** (`DELETE /api/v1/financial-status/<id>`) on each row, refreshing both the updater table and **Index / Summary**

**Independent Test**: Clicking **Edit** updates `Current Status` (positive/zero/negative) and refreshes; clicking **Delete** removes the record and refreshes

- [X] T004 [US2] Implement inline **Edit** (`Edit` → number input + `Save`/`Cancel` invoking `PUT /api/v1/financial-status/<id>`) and **Delete** (`DELETE /api/v1/financial-status/<id>`) row handlers, refreshing both `loadUpdaterRecords()` and `loadSummary()` in `static/finance-status.js`

---

## Phase 3: User Story 3 - Add New Record for Selected Period with Duplicate Prevention (Priority: P3)

**Goal**: Provide an **Add New Record** form for the selected global Period using `typeOfFund` & `assetClassType` lookup dropdowns and signed integer `financialStatus`, invoking `POST /api/v1/financial-status` and displaying clear `409` duplicate error messages

**Independent Test**: Submitting a new record saves it for the selected Period and refreshes both views; submitting a duplicate `(yearMonth, typeOfFund, assetClassType)` displays a clear error message

- [X] T005 [US3] Populate `#updater-add-fund` and `#updater-add-asset` from `/api/v1/financial-status/lookups` and handle `#updater-add-form` submission (`POST /api/v1/financial-status` for `updaterPeriod`, showing `201` success or `409`/`400`/`503` error banner, and refreshing both views on success) in `static/finance-status.js`

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Update tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T006 [P] Update `tests/test_finance_status_ui.py` to assert `"Finance Summary Updater"`, `updater-period-select`, `updater-records-body`, and `updater-add-form` are present in `GET /finance-status`
- [X] T007 [P] Update `README.md` and `docs/features.md` to document **Finance Summary Updater** and its Period-scoped add/edit/delete workflow
- [ ] T008 Run `python -m unittest discover -s tests` and validate against `specs/015-finance-summary-updater/quickstart.md`
