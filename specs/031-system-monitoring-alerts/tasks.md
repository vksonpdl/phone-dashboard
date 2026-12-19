---

description: "Task list for System Monitoring Alerts & Configured Rules Summary"
---

# Tasks: System Monitoring Alerts & Configured Rules Summary

**Input**: Design documents from `/specs/031-system-monitoring-alerts/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/031-system-monitoring-alerts/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/031-system-monitoring-alerts/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/031-system-monitoring-alerts/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/031-system-monitoring-alerts/data-model.md), [system-monitoring-alerts.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/031-system-monitoring-alerts/contracts/system-monitoring-alerts.md)

**Tests**: Unit tests are included per `SC-001`–`SC-003` (`tests/test_system_monitor.py`, `tests/test_alerts.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: CPU telemetry helper and `modules/system_monitor.py` skeleton

- [X] T001 Add `get_cpu_percent(sample_interval=0.1)` reading `/proc/stat` with safe `None` fallback when unavailable in `modules/system_info.py`
- [X] T002 Create `modules/system_monitor.py` skeleton importing `get_battery`, `get_ram`, `get_cpu_percent`, `dispatch_alert`, and `execute_device_shutdown`, with `_resource_warn_sent`, `_monitor_lock`, `_monitor_thread`, `_stop_event` in `modules/system_monitor.py`

---

## Phase 2: User Story 1 - High Temperature Critical Alert & Mandatory Shutdown (Priority: P1) 🎯 MVP

**Goal**: Trigger an `ERROR` alert (`POST /api/alerts` + Telegram) and mandatory device shutdown whenever valid battery/device temperature `>= 45°C`, ignoring `"N/A"` fallback telemetry.

**Independent Test**: Simulate `temp_c=45.0` (normally and with DB/Telegram failures) and `temp_c="N/A"`, verifying `ERROR` alert + unconditional shutdown at `>= 45°C` and no action for `"N/A"`.

### Implementation for User Story 1

- [X] T003 [US1] Implement `check_temperature_and_alert()` (`>= 45°C` `ERROR` alert + mandatory `shutdown_fn()`, ignoring `"N/A"`/invalid readings) in `modules/system_monitor.py`
- [X] T004 [P] [US1] Add unit tests for `>= 45°C` `ERROR` alert + mandatory shutdown (including DB/Telegram failure resilience) and `"N/A"` ignore guard in `tests/test_system_monitor.py`

---

## Phase 3: User Story 2 - CPU / Memory Warning (> 80%) and Critical Shutdown (> 90%) Alerts (Priority: P1)

**Goal**: Trigger `WARN` when CPU or RAM `> 80%` (no shutdown, duplicate suppression until `<= 80%`) and `ERROR` + mandatory shutdown when CPU or RAM `> 90%`, naming the crossed metric(s) and percentage(s).

**Independent Test**: Simulate CPU/RAM at `85%` (verifying `WARN` with no shutdown + hysteresis) and at `92%` (verifying `ERROR` + mandatory shutdown even on DB/Telegram failure).

### Implementation for User Story 2

- [X] T005 [US2] Implement `check_cpu_ram_and_alert()` (`> 80%` `WARN` with `_resource_warn_sent` hysteresis, `> 90%` `ERROR` + mandatory `shutdown_fn()`), `start_system_monitor()`, and `stop_system_monitor()` in `modules/system_monitor.py`
- [X] T006 [US2] Start `start_system_monitor()` alongside `start_battery_monitor()` on startup in `app.py`
- [X] T007 [P] [US2] Add unit tests for `> 80%` `WARN` (CPU, RAM, both simultaneously, hysteresis, no shutdown) and `> 90%` `ERROR` + mandatory shutdown (including DB/Telegram failure resilience) and `TELGRAM_BOT_ENABLE=false` in `tests/test_system_monitor.py`

---

## Phase 4: User Story 3 - Configured Alert Rules Summary in Alerts Tab (Priority: P2)

**Goal**: Display a compact, read-only **Configured Alert Rules** section above **System & Application Alerts** in the **Alerts** tab of **Patoli MotoHub-dashboard** listing all 6 active alerts with `Alert Type` badges, thresholds, and actions taken, matching Dark/Light mode.

**Independent Test**: Verify `static/index.html` renders the read-only **Configured Alert Rules** card above **System & Application Alerts** with all 6 rules and styled badges, and `tests/test_alerts.py` passes.

### Implementation for User Story 3

- [X] T008 [P] [US3] Add compact `.rules-card` / `.rules-table` styling in `static/style.css`
- [X] T009 [US3] Add read-only **Configured Alert Rules** card above **System & Application Alerts** inside `<section id="tab-alerts">` listing all 6 rules (`Low Battery Warning`, `Low Battery Critical`, `High Temperature`, `CPU / Memory Warning`, `CPU / Memory Critical`, `Cloudflared Start/Stop Failures`) in `static/index.html`
- [X] T010 [P] [US3] Add UI assertions for **Configured Alert Rules** card ordering and all 6 rules in `tests/test_alerts.py`

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T011 [P] Document High Temperature (`>= 45°C`), CPU/Memory (`> 80%` `WARN`, `> 90%` `ERROR`), `modules/system_monitor.py`, and Configured Alert Rules summary in `docs/features.md` and `docs/contributing.md`
- [X] T012 Run `python -m unittest tests.test_system_monitor tests.test_alerts -v` and verify all tests pass
