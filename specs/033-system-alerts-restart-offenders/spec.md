# Feature Specification: System Alerts Top-Offender Detection & Auto-Restart

**Feature Branch**: `033-system-alerts-restart-offenders`

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "Enhance the existing system monitoring alerts and update the Configured Alert Rules Summary in Patoli MotoHub-dashboard: 1) CPU / Memory Critical Alert (ERROR) when CPU or RAM > 93%: inspect running processes to identify top 1-3 apps/services consuming most CPU and/or Memory (name + %CPU / %MEM), insert ERROR alert + send Telegram notification with percentages, top offenders, and restarting notice, and execute mandatory system restart instead of shutdown (even if DB/Telegram fails). 2) CPU / Memory Warning Alert (WARN) when CPU or RAM > 80%: identify top 1-3 offending processes, insert WARN alert + send Telegram notification with percentages, top offenders, and updated warning that system will auto-restart if usage exceeds 93% (no restart/shutdown). 3) High Temperature Alert (ERROR) when temp >= 45°C: insert ERROR alert + send Telegram notification stating device is restarting due to high temperature, and execute mandatory system restart instead of shutdown (even if DB/Telegram fails). 4) Update Configured Alert Rules Summary in Alerts tab to reflect Auto-Restart for CPU/Memory Critical (>93%) and High Temperature (>=45°C) and updated warning text for CPU/Memory Warning."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - CPU / Memory Critical Alert (> 93%) with Top Offenders & Mandatory Restart (Priority: P1)

An authorized user needs the system to identify the top 1–3 CPU/memory-consuming processes, log an `ERROR` alert and notify Telegram (when enabled) with the usage percentages, top offenders, and restarting notice, and automatically **restart** the device when CPU or RAM exceeds `93%`—even if database logging or Telegram notification fails.

**Why this priority**: Restarting rather than shutting down recovers an overloaded always-on device automatically, and capturing top offending processes reveals the root cause before reboot.

**Independent Test**: Can be tested by simulating CPU or RAM `> 93%` with mocked process list data (normally and under DB/Telegram failures) and verifying the `ERROR` alert contains percentages, top 1–3 offenders (`name`, `%CPU`/`%MEM`), and restarting notice, and that the mandatory restart action executes unconditionally.

**Acceptance Scenarios**:

1. **Given** CPU or RAM usage exceeds `93%`, **When** system monitoring runs, **Then** the system inspects running processes to identify the top 1–3 CPU/Memory consumers, persists an `ERROR` alert and sends a Telegram message (when `TELGRAM_BOT_ENABLE` is true) containing the current CPU/RAM percentages, top offending processes, and a restarting notice, and executes the mandatory device restart.
2. **Given** CPU or RAM usage exceeds `93%` while DB insert or Telegram notification fails, **When** the alert workflow runs, **Then** failures are logged gracefully and the mandatory device restart still executes.

---

### User Story 2 - CPU / Memory Warning Alert (> 80%) with Top Offenders (Priority: P1)

An authorized user wants `WARN` alerts when CPU or RAM exceeds `80%` (and `<= 93%`) to include the top 1–3 offending processes and warn that the system will automatically **restart** if usage exceeds `93%`, without restarting or shutting down at the warning threshold.

**Why this priority**: Identifying top offenders at 80% lets the user diagnose runaway processes before a forced 93% reboot occurs.

**Independent Test**: Can be tested by simulating CPU or RAM at `85%` with mocked process data and verifying the `WARN` alert includes percentages, top 1–3 offenders, and the `93%` auto-restart warning, with neither restart nor shutdown triggered.

**Acceptance Scenarios**:

1. **Given** CPU or RAM usage exceeds `80%` (and neither exceeds `93%`), **When** system monitoring runs, **Then** a `WARN` alert is persisted and sent to Telegram (when enabled) with current percentages, top 1–3 offending processes (`name`, `%CPU` / `%MEM`), and a warning that the system will auto-restart if usage exceeds `93%`, without restarting or shutting down.

---

### User Story 3 - High Temperature Alert (>= 45°C) with Mandatory Restart & Rules Summary Update (Priority: P2)

An authorized user wants high-temperature (`>= 45°C`) alerts to state the device is **restarting** and trigger a mandatory **restart** (instead of shutdown), and wants the **Configured Alert Rules** summary in the **Alerts** tab of **Patoli MotoHub-dashboard** updated to show **Auto-Restart** for High Temperature and CPU/Memory Critical (`> 93%`) plus the updated CPU/Memory Warning text.

**Why this priority**: Keeps recovery behavior consistent across thermal and resource critical alerts and keeps dashboard documentation accurate.

**Independent Test**: Can be tested by simulating `temp_c >= 45°C` (verifying `"restarting"` message + mandatory restart even on DB/Telegram failure) and inspecting the **Configured Alert Rules** summary in **Patoli MotoHub-dashboard**.

**Acceptance Scenarios**:

1. **Given** valid temperature telemetry reaches or exceeds `45°C`, **When** system monitoring runs, **Then** an `ERROR` alert and Telegram notice (when enabled) state that the device is restarting due to high temperature, and mandatory device restart executes even if DB or Telegram fails.
2. **Given** a user opens the **Alerts** tab in **Patoli MotoHub-dashboard**, **When** **Configured Alert Rules** renders, **Then** `High Temperature` (`>= 45°C`) and `CPU / Memory Critical` (`> 93%`) show **Auto-Restart** and `CPU / Memory Warning` (`> 80%`) reflects the `93%` auto-restart warning.

---

### Edge Cases

- **Process Inspection Unavailable**: If process inspection fails or returns no processes, the alert still succeeds with a safe fallback (e.g., `"Top offenders: unavailable"`), never blocking alerts or mandatory restart.
- **Low Battery Critical Unchanged**: `Low Battery Critical` (`< 25%`) continues to perform **Auto-Shutdown** (only High Temperature and CPU/Memory Critical switch to **Auto-Restart**).
- **Telegram Disabled (`TELGRAM_BOT_ENABLE=false`)**: Zero Telegram calls are made while DB persistence and mandatory restart still operate.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST inspect running processes to identify the top 1–3 CPU/Memory consumers (process name and `%CPU` / `%MEM`) when CPU or RAM crosses `80%` or `93%`, with safe fallback if process inspection fails.
- **FR-002**: When CPU or RAM exceeds `93%`, system MUST dispatch an `ERROR` alert (DB + Telegram when enabled) with current percentages, top 1–3 offending processes, and a restarting notice, and MUST execute mandatory device restart even if DB or Telegram fails.
- **FR-003**: When CPU or RAM exceeds `80%` (`<= 93%`), system MUST dispatch a `WARN` alert (DB + Telegram when enabled) with current percentages, top 1–3 offending processes, and a warning that the system will auto-restart above `93%`, without restarting or shutting down.
- **FR-004**: When temperature reaches or exceeds `45°C`, system MUST dispatch an `ERROR` alert (DB + Telegram when enabled) stating the device is restarting due to high temperature, and MUST execute mandatory device restart even if DB or Telegram fails.
- **FR-005**: The **Configured Alert Rules** summary in **Patoli MotoHub-dashboard** MUST display `> 93%` and **Auto-Restart** for `CPU / Memory Critical`, **Auto-Restart** for `High Temperature`, and the `93%` auto-restart warning text for `CPU / Memory Warning`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of simulated `> 93%` CPU/RAM and `>= 45°C` temperature events dispatch `ERROR` alerts (including top 1–3 offenders for CPU/RAM) and execute mandatory device restart even when DB or Telegram fails.
- **SC-002**: 100% of simulated `> 80%` (`<= 93%`) CPU/RAM events dispatch `WARN` alerts with top 1–3 offenders and `93%` auto-restart warning without triggering restart or shutdown.
- **SC-003**: **Configured Alert Rules** in the **Alerts** tab accurately displays `> 93%` and **Auto-Restart** for thermal and CPU/RAM critical rules.

## Assumptions

- Top offending processes are gathered using Python stdlib `subprocess` calling `ps` (e.g., `ps -eo comm,pcpu,pmem --sort=-pcpu` / `-pmem`) with safe fallback if `ps` is unavailable, requiring zero new third-party dependencies.
- Device restart executes a configurable command (`SYSTEM_RESTART_CMD`, defaulting to `tsu -c "reboot"` / `reboot`) cleanly without blocking on failures.
