---

description: "Task list for Theme Toggle Consistency & Alerts Header Rename"
---

# Tasks: Theme Toggle Consistency & Alerts Header Rename

**Input**: Design documents from `/specs/028-theme-toggle-alerts-header/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/028-theme-toggle-alerts-header/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/028-theme-toggle-alerts-header/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/028-theme-toggle-alerts-header/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/028-theme-toggle-alerts-header/data-model.md)

**Tests**: Unit tests are included per `SC-001`–`SC-002` (`tests/test_finance_status_ui.py`, `tests/test_alerts.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Consistent Dark/Light Mode Toggle in Finance Status Tracker (Priority: P1) 🎯 MVP

**Goal**: Match the Dark/Light mode toggle button in **Finance Status Tracker** to the design, header placement, `"🌙 Dark"` / `"☀️ Light"` label/icon, and `localStorage` behavior of **Patoli MotoHub-dashboard**.

**Independent Test**: Inspect `#theme-toggle-btn` in `static/finance-status.html`, `static/finance-status.css`, and `static/finance-status.js` and verify `tests/test_finance_status_ui.py` passes.

### Implementation for User Story 1

- [X] T001 [P] [US1] Update `#theme-toggle-btn` in `static/finance-status.html` with `title="Toggle Dark/Light Mode"` and `"🌙 Dark"` initial text matching `static/index.html`
- [X] T002 [P] [US1] Align `.theme-toggle-btn` styling in `static/finance-status.css` with `.btn` in `static/style.css`
- [X] T003 [US1] Update `applyTheme()`, `initTheme()`, and click handler in `static/finance-status.js` to set `"☀️ Light"` / `"🌙 Dark"` labels and synchronize `motohub-theme` and `financeStatusTheme` in `localStorage`
- [X] T004 [P] [US1] Update theme toggle assertions in `tests/test_finance_status_ui.py` to verify `"🌙 Dark"` / `"☀️ Light"` consistency

**Checkpoint**: User Story 1 is complete and independently testable

---

## Phase 2: User Story 2 - Rename Alerts Table Column Header to GENERATED AT (Priority: P2)

**Goal**: Rename the Alerts tab timestamp column header in **Patoli MotoHub-dashboard** from `CREATED AT` to `GENERATED AT` while preserving `created_at` sorting and indicators.

**Independent Test**: Verify `static/index.html` renders `"Generated At"` (displayed as `GENERATED AT`) in the Alerts table and `tests/test_alerts.py` passes.

### Implementation for User Story 2

- [X] T005 [P] [US2] Rename `{ key: "created_at", label: "Created At" }` to `{ key: "created_at", label: "Generated At" }` in `static/index.html`
- [X] T006 [P] [US2] Add `"Generated At"` Alerts tab header assertion in `tests/test_alerts.py`

**Checkpoint**: Both user stories are complete and independently testable

---

## Phase 3: Polish & Cross-Cutting Concerns

**Purpose**: Documentation review and final test verification

- [X] T007 [P] Review `docs/features.md` and update Alerts / theme toggle notes if needed in `docs/features.md`
- [X] T008 Run `python -m unittest tests.test_alerts tests.test_finance_status_ui -v` and verify all tests pass

---

## Dependencies & Execution Order

- **User Story 1 (`T001`–`T004`)** and **User Story 2 (`T005`–`T006`)** touch separate files and can be implemented in parallel.
- **Polish (`T007`–`T008`)** runs after Phases 1 and 2.
