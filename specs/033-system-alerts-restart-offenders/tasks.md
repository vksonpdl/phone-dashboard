---

description: "Task list for System Alerts Top-Offender Detection & Auto-Restart"
---

# Tasks: System Alerts Top-Offender Detection & Auto-Restart

**Input**: Design documents from `/specs/033-system-alerts-restart-offenders/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/033-system-alerts-restart-offenders/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/033-system-alerts-restart-offenders/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/033-system-alerts-restart-offenders/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/033-system-alerts-restart-offenders/data-model.md), [system-alerts-restart-offenders.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/033-system-alerts-restart-offenders/contracts/system-alerts-restart-offenders.md)

**Tests**: Unit tests are included per `SC-001`–`SC-003` (`tests/test_system_monitor.py`, `tests/test_alerts.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Foundational (Shared Helpers)

**Purpose**: Process inspection and mandatory device restart helpers

- [X] T001 Implement `get_top_offenders(limit=3)` (via `ps -eo comm,pcpu,pmem` with safe `[]` fallback) and `execute_device_restart()` (`SYSTEM_RESTART_CMD`, default `"tsu -c 'reboot'"`) in `modules/system_monitor.py`

---

## Phase 2: User Story 1 - CPU / Memory Critical Alert (> 93%) with Top Offenders & Mandatory Restart (Priority: P1) 🎯 MVP

**Goal**: Update critical CPU/RAM threshold to `> 93%`, include top 1–3 offending processes (`name`, `%CPU`, `%MEM`) and restarting notice in the `ERROR` alert, and execute mandatory device restart even if DB/Telegram fails.

**Independent Test**: Simulate CPU/RAM `> 93%` with mocked `top_offenders_fn`, verify `ERROR` alert includes percentages + offenders + restarting notice, and verify `restart_fn` runs even when DB and Telegram fail.

### Implementation for User Story 1

- [X] T002 [US1] Update `RESOURCE_ERROR_THRESHOLD` default to `93` and update `check_cpu_ram_and_alert()` critical branch to include top 1–3 offenders + restarting notice and call `restart_fn()` (`execute_device_restart`) unconditionally in `modules/system_monitor.py`
- [X] T003 [P] [US1] Update/add unit tests in `tests/test_system_monitor.py` verifying `> 93%` `ERROR` alert with top 1–3 offenders, restarting notice, and mandatory restart on DB/Telegram failure

---

## Phase 3: User Story 2 - CPU / Memory Warning Alert (> 80%) with Top Offenders (Priority: P1)

**Goal**: Include top 1–3 offending processes and updated `> 93%` auto-restart warning in `WARN` alerts when CPU or RAM `> 80%` (`<= 93%`), with no restart or shutdown.

**Independent Test**: Simulate CPU/RAM at `85%` with mocked `top_offenders_fn`, verify `WARN` alert includes percentages, top 1–3 offenders, and `93%` auto-restart warning, with neither restart nor shutdown called.

### Implementation for User Story 2

- [X] T004 [US2] Update `check_cpu_ram_and_alert()` warning (`> 80%`) branch to include top 1–3 offenders and `> 93%` auto-restart warning text in `modules/system_monitor.py`
- [X] T005 [P] [US2] Update/add unit tests in `tests/test_system_monitor.py` verifying `> 80%` `WARN` alert includes top 1–3 offenders and `93%` auto-restart warning with no restart/shutdown

---

## Phase 4: User Story 3 - High Temperature Alert (>= 45°C) with Mandatory Restart & Rules Summary Update (Priority: P2)

**Goal**: Switch `High Temperature` (`>= 45°C`) to mandatory restart with `"restarting due to high temperature"` message, and update **Configured Alert Rules** in `static/index.html` to reflect `Auto-Restart` and `> 93%`.

**Independent Test**: Simulate `temp_c >= 45.0` (verifying restarting notice + mandatory restart on DB/Telegram failure) and verify `static/index.html` displays `Auto-Restart` and `> 93%` in `#configured-alert-rules`.

### Implementation for User Story 3

- [X] T006 [US3] Update `check_temperature_and_alert()` to state the device is restarting due to high temperature and call `restart_fn()` (`execute_device_restart`) unconditionally in `modules/system_monitor.py`
- [X] T007 [P] [US3] Update **Configured Alert Rules** table in `static/index.html` to show `Auto-Restart` for `High Temperature` and `CPU / Memory Critical` (`> 93%`) and updated `93%` auto-restart warning text for `CPU / Memory Warning`
- [X] T008 [P] [US3] Update temperature unit tests in `tests/test_system_monitor.py` and **Configured Alert Rules** assertions in `tests/test_alerts.py`

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T009 [P] Update `docs/features.md` to reflect `Auto-Restart`, `> 93%` critical threshold, and top 1–3 offending process reporting
- [X] T010 Run `python -m unittest tests.test_system_monitor tests.test_alerts -v` and verify all tests pass
