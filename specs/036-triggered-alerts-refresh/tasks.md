---

description: "Task list for Triggered Alerts Tab & Auto-Refresh Countdown"
---

# Tasks: Triggered Alerts Tab & Auto-Refresh Countdown

**Input**: Design documents from `/specs/036-triggered-alerts-refresh/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/036-triggered-alerts-refresh/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/036-triggered-alerts-refresh/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/036-triggered-alerts-refresh/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/036-triggered-alerts-refresh/data-model.md), [ui-triggered-alerts-refresh.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/036-triggered-alerts-refresh/contracts/ui-triggered-alerts-refresh.md)

**Tests**: UI verification assertions in `tests/test_alerts.py`.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Reorganize Alerts Tab as "Triggered Alerts" Without Configured Rules Block (Priority: P1) 🎯 MVP

**Goal**: Rename the **Alerts** tab to **Triggered Alerts**, move it immediately after **Telegram Actions**, and remove `#configured-alert-rules` from `#tab-alerts`.

**Independent Test**: Load `/` and verify **Triggered Alerts** appears after **Telegram Actions** with no **Configured Alert Rules** card.

### Implementation for User Story 1

- [X] T001 [US1] Rename the `Alerts` tab button to `Triggered Alerts`, move it immediately after `Telegram Actions` in `<nav class="tabs">`, and remove `#configured-alert-rules` from `#tab-alerts` in `static/index.html`

**Checkpoint**: User Story 1 is functional and independently testable

---

## Phase 2: User Story 2 - Default 30s Auto-Refresh & Visual Countdown Progress Bar (Priority: P1)

**Goal**: Set default auto-refresh to `30s` (`30000`) and display a smooth header countdown progress bar that resets on automatic/manual refreshes and interval changes, and clears on `Off`.

**Independent Test**: Load `/`, confirm `30s` is selected by default, observe `#refresh-progress-bar` counting down smoothly and resetting on refresh/interval change, and verify `0%` when set to `Off`.

### Implementation for User Story 2

- [X] T002 [US2] Set `<option value="30000" selected>30s</option>` and `let refreshMs = 30000;`, add `#refresh-progress-track` / `#refresh-progress-bar` inside `<header>`, and implement `requestAnimationFrame` countdown progress tracking (resetting on automatic refresh, `#refresh-now`, tab click, and `#refresh-select` change, and clearing on `Off`) in `static/index.html`
- [X] T003 [P] [US2] Add Light/Dark theme-aware styling for `.refresh-progress-track` and `.refresh-progress-bar` in `static/style.css`

**Checkpoint**: Both user stories are complete and independently testable

---

## Phase 3: Polish & Cross-Cutting Concerns

**Purpose**: Test updates, documentation synchronization, and final verification

- [X] T004 [P] Update `tests/test_alerts.py` to assert `Triggered Alerts` appears after `Telegram Actions`, `#configured-alert-rules` is absent, `30s` (`30000`) is default selected, and `#refresh-progress-bar` is present
- [X] T005 [P] Update `docs/features.md` to reflect the renamed **Triggered Alerts** tab and removal of the **Configured Alert Rules** summary
- [X] T006 Run `python -m unittest tests.test_alerts tests.test_system_info -v` and verify all tests pass

---

## Dependencies & Execution Order

- `T001` and `T002` both modify `static/index.html` (`T001` first, or combined cleanly in one edit pass).
- `T003` (`static/style.css`), `T004` (`tests/test_alerts.py`), and `T005` (`docs/features.md`) can run in parallel.
- `T006` runs last to verify all changes.
