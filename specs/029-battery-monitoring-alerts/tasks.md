---

description: "Task list for Battery Monitoring Alerts & Auto-Shutdown"
---

# Tasks: Battery Monitoring Alerts & Auto-Shutdown

**Input**: Design documents from `/specs/029-battery-monitoring-alerts/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/029-battery-monitoring-alerts/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/029-battery-monitoring-alerts/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/029-battery-monitoring-alerts/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/029-battery-monitoring-alerts/data-model.md), [battery-monitoring-alerts.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/029-battery-monitoring-alerts/contracts/battery-monitoring-alerts.md)

**Tests**: Unit tests are included per `SC-001`–`SC-003` (`tests/test_battery_monitor.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize `modules/battery_monitor.py` module skeleton

- [X] T001 Create `modules/battery_monitor.py` module skeleton with stdlib imports (`json`, `logging`, `os`, `shlex`, `subprocess`, `threading`, `urllib.request`) and state variables (`_warn_sent`, `_monitor_lock`, `_monitor_thread`, `_stop_event`) in `modules/battery_monitor.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Fault-isolated dual-channel alert dispatcher per Constitution Principles VII and IX

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Implement `_persist_alert_via_api(alert_type, alert_message)` calling `POST /api/alerts` (`ALERTS_API_URL`, `X-API-Key` header if `API_KEY` is set) and `_send_telegram_alert(alert_type, alert_message)` (guarded by `telegram_bot.is_bot_enabled()`, sending to `ALLOWED_USER_ID` via `BOT_TOKEN`/`bot`) in `modules/battery_monitor.py`
- [X] T003 Implement `dispatch_alert(alert_type, alert_message, persist_fn=None, notify_fn=None)` executing both channels in independent `try/except Exception` blocks with graceful error logging in `modules/battery_monitor.py`

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Low Battery Warning Alert (WARN) (Priority: P1) 🎯 MVP

**Goal**: Trigger a `WARN` alert (`POST /api/alerts` + Telegram) when discharging battery drops below `35%` (`>= 25%`), including current percentage and `25%` auto-shutdown warning, with duplicate-warning suppression.

**Independent Test**: Simulate battery dropping to `32%` (`is_charging=False`) and `31%`, verifying one `WARN` alert with percentage and `25%` warning, and reset upon recovery above `35%` or charging.

### Implementation for User Story 1

- [X] T004 [US1] Implement `WARN` (`< 35%`, `>= 25%`) evaluation, message formatting (current percentage + `25%` auto-shutdown warning), and `_warn_sent` hysteresis in `check_battery_and_alert()` in `modules/battery_monitor.py`
- [X] T005 [P] [US1] Add unit tests for `WARN` `< 35%` trigger, message contents, duplicate-warning suppression, and recovery reset in `tests/test_battery_monitor.py`

**Checkpoint**: User Story 1 is functional and independently testable

---

## Phase 4: User Story 2 - Critical Low Battery Shutdown Alert & Mandatory Shutdown (ERROR) (Priority: P1)

**Goal**: Trigger an `ERROR` alert (`POST /api/alerts` + Telegram stating device is shutting down due to low battery to prevent battery drain) when battery drops below `25%`, and execute mandatory device shutdown even if DB or Telegram fails.

**Independent Test**: Simulate battery dropping to `24%` (`is_charging=False`) normally, with DB failure, and with Telegram failure, verifying `ERROR` alert + mandatory `shutdown_fn()` execution in all cases.

### Implementation for User Story 2

- [X] T006 [US2] Implement `execute_device_shutdown()` (`BATTERY_SHUTDOWN_CMD`, default `su -c "reboot -p"`) and `< 25%` `ERROR` alert + unconditional `shutdown_fn()` execution in `check_battery_and_alert()` and background daemon `start_battery_monitor()` / `stop_battery_monitor()` in `modules/battery_monitor.py`
- [X] T007 [P] [US2] Add unit tests for `ERROR` `< 25%` alert, mandatory shutdown execution, and shutdown continuing when DB insert or Telegram notification raises an exception in `tests/test_battery_monitor.py`

**Checkpoint**: Both P1 user stories are complete and independently testable

---

## Phase 5: User Story 3 - Dual-Channel Fault Isolation & Safe Environment Fallbacks (Priority: P2)

**Goal**: Ensure unavailable telemetry (`status == "Unknown"`), charging state (`is_charging == True`), and `TELGRAM_BOT_ENABLE=false` are handled safely without false shutdowns or Telegram API calls.

**Independent Test**: Simulate `status="Unknown"`, `is_charging=True`, and `TELGRAM_BOT_ENABLE=false` and verify zero false alerts/shutdowns and zero Telegram calls.

### Implementation for User Story 3

- [X] T008 [US3] Enforce `status != "Unknown"`, `not is_charging`, and integer `0..100` guards in `check_battery_and_alert()` and `reset_battery_monitor_state()` in `modules/battery_monitor.py`
- [X] T009 [P] [US3] Add unit tests for `"Unknown"` fallback telemetry, charging state suppression, and `TELGRAM_BOT_ENABLE=false` gating in `tests/test_battery_monitor.py`

**Checkpoint**: All user stories are independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T010 [P] Document battery monitoring alerts (`WARN` `< 35%`, `ERROR` `< 25%` + mandatory shutdown) and env vars in `docs/features.md`, `docs/api.md`, and `docs/contributing.md`
- [X] T011 Run `python -m unittest tests.test_battery_monitor -v` and verify all tests pass
