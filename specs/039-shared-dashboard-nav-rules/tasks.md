---

description: "Task list for Shared Dashboard Navigation Bar & Governance Rules"
---

# Tasks: Shared Dashboard Navigation Bar & Governance Rules

**Input**: Design documents from `/specs/039-shared-dashboard-nav-rules/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/039-shared-dashboard-nav-rules/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/039-shared-dashboard-nav-rules/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/039-shared-dashboard-nav-rules/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/039-shared-dashboard-nav-rules/data-model.md), [shared-nav.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/039-shared-dashboard-nav-rules/contracts/shared-nav.md)

**Tests**: UI & auth navigation assertions in `tests/test_alerts.py` and `tests/test_finance_auth.py`.

**Organization**: Tasks are grouped by user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Shared Top Navigation Bar Across Dashboards (Priority: P1) 🎯 MVP

**Goal**: Add a consistent, mobile-friendly, Light/Dark-aware shared top navigation bar across `/` and `/finance-status` with active-state highlighting and preserved auth redirects and Finance Logout placement.

**Independent Test**: Load `/` (verify **Patoli MotoHub** active), click **Finance Status Tracker** while logged out (verify redirect to `/login?next=/finance-status`), sign in, and verify `/finance-status` shows **Finance Status Tracker** active alongside the header Logout button.

### Implementation

- [X] T001 [P] [US1] Create `static/shared-nav.css` with responsive, Light/Dark theme-aware `.global-nav`, `.global-nav-link`, `.global-nav-link.active`, and `@media print` styles
- [X] T002 [P] [US1] Link `/static/shared-nav.css` and add `<nav class="global-nav" aria-label="Dashboards">` with `Patoli MotoHub` (`/` active) and `Finance Status Tracker` (`/finance-status`) in `static/index.html`
- [X] T003 [P] [US1] Link `/static/shared-nav.css` and add `<nav class="global-nav" aria-label="Dashboards">` with `Patoli MotoHub` (`/`) and `Finance Status Tracker` (`/finance-status` active) above `<header>` in `static/finance-status.html`
- [X] T004 [US1] Add shared navigation bar and active-state assertions to `tests/test_alerts.py` and `tests/test_finance_auth.py`

**Checkpoint**: Both dashboards share the responsive top navigation bar with active indicators and preserved auth behavior

---

## Phase 2: User Story 2 - Constitution Rules for New Dashboards (Priority: P1)

**Goal**: Codify Shared Navigation Bar Inclusion and Telegram Device Info URL Registration in `.specify/memory/constitution.md` alongside the existing Access-Control Classification Check.

**Independent Test**: Inspect `.specify/memory/constitution.md` for Principle XII documenting both mandatory rules.

### Implementation

- [X] T005 [P] [US2] Amend `.specify/memory/constitution.md` (`1.6.0` to `1.7.0`) to add Principle XII (**New Dashboard Navigation & Telegram URL Registration**)

---

## Phase 3: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T006 [P] Document the shared top navigation bar across `/` and `/finance-status` in `docs/features.md`
- [X] T007 Run `python -m unittest tests.test_finance_auth tests.test_alerts tests.test_system_info -v` and verify all tests pass

---

## Dependencies & Execution Order

- `T001`, `T002`, `T003`, `T005`, `T006` can all run in parallel.
- `T004` runs after `T002` and `T003`.
- `T007` runs last.
