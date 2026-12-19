---

description: "Task list for Telegram Actions Tab & Cloudflared Cleanup"
---

# Tasks: Telegram Actions Tab & Cloudflared Cleanup

**Input**: Design documents from `/specs/035-telegram-actions-cleanup/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/035-telegram-actions-cleanup/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/035-telegram-actions-cleanup/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/035-telegram-actions-cleanup/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/035-telegram-actions-cleanup/data-model.md), [ui-telegram-actions.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/035-telegram-actions-cleanup/contracts/ui-telegram-actions.md)

**Tests**: Verification tests are included in `tests/test_alerts.py`, `tests/test_telegram_bot.py`, and `tests/test_system_monitor.py`.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Add Telegram Actions Reference Tab in Patoli MotoHub Dashboard (Priority: P1) 🎯 MVP

**Goal**: Add a dedicated, read-only **Telegram Actions** tab to Patoli MotoHub-dashboard documenting all active Bot Commands / Interactive Actions and Automated Outbound Alerts & Notifications, styled consistently with Light/Dark Mode.

**Independent Test**: Open `/`, click **Telegram Actions**, verify both reference tables and the maintenance note render cleanly in Light Mode and Dark Mode.

### Implementation for User Story 1

- [X] T001 [US1] Add the `Telegram Actions` navigation button (`data-tab="telegram-actions"`) and `<section id="tab-telegram-actions" class="tab-panel">` containing the maintenance note banner, **Bot Commands / Interactive Actions** table, and **Automated Outbound Alerts & Notifications** table in `static/index.html`
- [X] T002 [P] [US1] Add theme-aware styling for the Telegram Actions maintenance note and inline command badges/code blocks in `static/style.css`
- [X] T003 [P] [US1] Add assertions verifying the `Telegram Actions` tab, both sections, and maintenance note in `tests/test_alerts.py`

**Checkpoint**: User Story 1 is functional and independently testable

---

## Phase 2: User Story 2 - Remove Cloudflared Integration & References (Priority: P1)

**Goal**: Remove all `cloudflared` code, Telegram commands/buttons, auto-stop timers, `WARN` alerts, dashboard rule entry, and active documentation/test references.

**Independent Test**: Verify `modules/cloudflared_tunnel.py` and `tests/test_cloudflared_tunnel.py` are deleted and zero `cloudflared` references remain in active code, UI, tests, or docs.

### Implementation for User Story 2

- [X] T004 [P] [US2] Delete `modules/cloudflared_tunnel.py` and `tests/test_cloudflared_tunnel.py`
- [X] T005 [US2] Remove `cloudflared` imports, keyboard buttons (`Start cloudflared`, `Stop cloudflared`), handlers (`handle_start_cloudflared`, `handle_stop_cloudflared`, `_record_cloudflared_warn_alert`, `_notify_tunnel_auto_stopped`), and handler registrations in `modules/telegram_bot.py`
- [X] T006 [US2] Remove the `Cloudflared Start/Stop Failures` row from `#configured-alert-rules` in `static/index.html`
- [X] T007 [P] [US2] Update `tests/test_alerts.py` (assert `Cloudflared Start/Stop Failures` is absent), `tests/test_telegram_bot.py` (assert `Start cloudflared` / `Stop cloudflared` are absent from `main_menu_keyboard()`), and `tests/test_system_monitor.py` (replace `cloudflared` mock process name with `ffmpeg`)
- [X] T008 [P] [US2] Remove `cloudflared` references from `docs/features.md` and `docs/contributing.md`

**Checkpoint**: Both P1 user stories are complete and independently testable

---

## Phase 3: User Story 3 - Enforce Telegram Actions Documentation Maintenance Rule (Priority: P2)

**Goal**: Codify the rule requiring any future addition, modification, or removal of Telegram bot commands, outbound alerts, or automated Telegram messages to update the **Telegram Actions** tab in Patoli MotoHub-dashboard in the same change.

**Independent Test**: Verify the synchronization rule is explicitly documented in `.specify/memory/constitution.md`, `README.md`, `docs/features.md`, `docs/contributing.md`, and `modules/telegram_bot.py`.

### Implementation for User Story 3

- [X] T009 [P] [US3] Amend `.specify/memory/constitution.md` (bump `1.4.0` to `1.5.0`) to add Principle X (**Telegram Actions Tab Synchronization**)
- [X] T010 [P] [US3] Document the **Telegram Actions** tab and its synchronization rule in `README.md`, `docs/features.md`, `docs/contributing.md`, and as a top-level comment in `modules/telegram_bot.py`

**Checkpoint**: All user stories are complete and independently testable

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Final verification across codebase, UI, docs, and unit tests

- [X] T011 Search `modules/`, `static/`, `tests/`, `docs/`, and `README.md` to confirm zero `cloudflared` references remain, and run `python -m unittest tests.test_alerts tests.test_telegram_bot tests.test_system_monitor tests.test_system_info -v`

---

## Dependencies & Execution Order

### Phase Dependencies

- **User Story 1 (Phase 1)**: Can start immediately (`T001`, `T002`, `T003`). Note `T001` and `T006` both edit `static/index.html`, so run `T001` before `T006` (or combine cleanly).
- **User Story 2 (Phase 2)**: `T004`, `T005`, `T007`, `T008` can run in parallel; `T006` follows `T001` on `static/index.html`.
- **User Story 3 (Phase 3)**: `T009` and `T010` can run in parallel (after `T005`/`T008` if editing `modules/telegram_bot.py` / `docs/features.md` / `docs/contributing.md`).
- **Polish (Phase 4)**: Runs after all user stories are complete.

### Parallel Opportunities

- `T002` (`static/style.css`) and `T003` (`tests/test_alerts.py`) can run in parallel with `T001` (`static/index.html`).
- `T004` (file deletions) and `T005` (`modules/telegram_bot.py`) can run in parallel.
- `T009` (`.specify/memory/constitution.md`) can run in parallel with other tasks.

---

## Implementation Strategy

### MVP First (User Story 1 + User Story 2)

1. Complete Phase 1 (`T001`–`T003`) to deliver the **Telegram Actions** tab.
2. Complete Phase 2 (`T004`–`T008`) to remove all `cloudflared` code, UI rules, and references.
3. Complete Phase 3 (`T009`–`T010`) to codify the documentation maintenance rule.
4. Run Phase 4 (`T011`) verification.
