---

description: "Task list for Telegram Device Shut Down & Restart Actions"
---

# Tasks: Telegram Device Shut Down & Restart Actions

**Input**: Design documents from `/specs/048-telegram-power-actions/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/telegram-power-actions.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup & Baseline

- [X] T001 Verify existing `tests.test_system_monitor` baseline tests in `tests/test_system_monitor.py`

---

## Phase 2: User Story 1 & 2 - Power Command Execution, Two-Step Confirmation & Authorization (Priority: P1) 🎯 MVP

- [X] T002 [P] [US1] Implement `execute_power_command(action)` in `modules/system_monitor.py` supporting `shutdown` (`tsu -c 'svc power shutdown'` with fallback `tsu -c 'reboot -p'`, or `SYSTEM_SHUTDOWN_CMD`) and `restart` (`tsu -c 'svc power reboot'` with fallback `tsu -c 'reboot'`, or `SYSTEM_RESTART_CMD`), returning `(ok, detail)` and reusing it from `execute_device_restart()`
- [X] T003 [US1] Add **Device Shut Down** and **Device Restart** to `main_menu_keyboard()`, register `/shutdown`, `/restart`, text triggers, and `callback_query_handler` in `modules/telegram_bot.py` with thread-safe `_pending_power_confirmations` (45-second TTL), inline Confirm/Cancel buttons (`⚠️ Confirm Shut Down` / `🔄 Confirm Restart` / `❌ Cancel`), intervening-command cancellation, pre-execution Telegram notice, and lifecycle logging
- [X] T004 [US2] Enforce authorized user/chat checks (`ALLOWED_USER_ID` and optional `TELEGRAM_CHAT_ID`) on both power request initiation and inline confirmation callbacks in `modules/telegram_bot.py`, logging unauthorized attempts and reporting power command errors cleanly

---

## Phase 3: User Story 3 - Telegram Actions Tab Sync & Unit Tests (Priority: P2)

- [X] T005 [P] [US3] Document `/shutdown` (**Device Shut Down**) and `/restart` (**Device Restart**) with their two-step confirmation flow in the **Telegram Actions** tab of `static/index.html` (Constitution Principle X)
- [X] T006 [US3] Create `tests/test_telegram_power_actions.py` testing: two-step inline confirmation prompt, Confirm sends final notice before `execute_power_command`, Cancel & intervening command & 45s expiry abort without executing OS commands, unauthorized user/chat rejection, OS command failure reporting, and `static/index.html` Telegram Actions tab coverage

---

## Phase 4: Polish & Cross-Cutting Concerns

- [X] T007 Run `tests.test_telegram_power_actions` and `tests.test_system_monitor` and verify all tests pass
