# Feature Specification: System Monitoring Alerts & Configured Rules Summary

**Feature Branch**: `031-system-monitoring-alerts`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Create three new system monitoring alerts and enhance the Alerts tab in Patoli MotoHub-dashboard: 1) Temperature Threshold Reached Alert (ERROR) when battery/device temperature >= 45°C: DB insert + Telegram notification + mandatory shutdown (even if DB/Telegram fails). 2) CPU / Memory Threshold — Warning Alert (WARN) when CPU or RAM > 80%: DB insert + Telegram notification specifying metric(s) and percentage, no shutdown. 3) CPU / Memory Threshold — Error Alert (ERROR) when CPU or RAM > 90%: DB insert + Telegram notification + mandatory shutdown (even if DB/Telegram fails). 4) Dashboard Enhancement — Configured Alert Rules Summary: compact read-only section above System & Application Alerts table in Alerts tab listing Alert Name, Alert Type badge, Trigger Condition/Threshold, and Action Taken for all 6 active alerts, matching existing styling and Dark/Light mode."

## Clarifications

### Session 2026-12-18

- Q: What should the trigger threshold be for the CPU / Memory Threshold — Error Alert (`alert_type = ERROR`)? → A: `> 90%` (updated from `93%`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - High Temperature Critical Alert & Mandatory Shutdown (ERROR) (Priority: P1)

An authorized user running the dashboard on an always-on phone wants the system to automatically record an `ERROR` alert, notify them on Telegram (when enabled), and shut down the device whenever battery/device temperature reaches or exceeds `45°C` so the battery is protected from thermal damage.

**Why this priority**: Thermal runaway/overheating on an always-on device poses immediate hardware and safety risk.

**Independent Test**: Can be tested by simulating battery/device temperature `>= 45°C` (including under DB-failure and Telegram-failure conditions) and verifying that the `ERROR` alert includes the current temperature and threshold, Telegram notification is attempted when enabled, and mandatory device shutdown always executes.

**Acceptance Scenarios**:

1. **Given** valid temperature telemetry reaches or exceeds `45°C`, **When** system monitoring runs, **Then** an `ERROR` alert is persisted via `POST /api/alerts` with the current temperature and `45°C` threshold details, a Telegram notification stating the device is shutting down due to high temperature is sent to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true), and the device shutdown command executes.
2. **Given** temperature reaches or exceeds `45°C` while database insertion or Telegram delivery fails, **When** the alert workflow runs, **Then** failures are logged gracefully and the mandatory shutdown command still executes without being blocked.

---

### User Story 2 - CPU / Memory Warning (> 80%) and Critical Shutdown (> 90%) Alerts (Priority: P1)

An authorized user wants early `WARN` alerts when CPU or RAM usage exceeds `80%` (without shutting down) and `ERROR` alerts with mandatory shutdown when CPU or RAM usage exceeds `90%` so resource exhaustion is caught early and critical hangs trigger a clean power-off.

**Why this priority**: Prevents silent resource exhaustion and ensures critical overload triggers a protective shutdown.

**Independent Test**: Can be tested by simulating CPU or RAM usage at `85%` (verifying `WARN` alert naming the crossed metric(s) and percentage with no shutdown, plus duplicate-warning suppression until recovery) and at `95%` (verifying `ERROR` alert + Telegram shutdown notice + mandatory shutdown even if DB/Telegram fails).

**Acceptance Scenarios**:

1. **Given** CPU usage or RAM usage exceeds `80%` (and neither exceeds `90%`), **When** system monitoring runs, **Then** a `WARN` alert is persisted and sent to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true) specifying which metric(s) (`CPU` and/or `RAM`) crossed the threshold and their current percentage(s), and no device shutdown occurs.
2. **Given** CPU usage or RAM usage exceeds `90%`, **When** system monitoring runs, **Then** an `ERROR` alert is persisted and sent to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true) specifying the crossed metric(s), percentage(s), and shutdown notice, and the mandatory device shutdown command executes even if DB or Telegram fails.

---

### User Story 3 - Configured Alert Rules Summary in Alerts Tab (Priority: P2)

An authorized user viewing the **Alerts** tab in **Patoli MotoHub-dashboard** wants a compact, read-only summary card/table positioned above the **System & Application Alerts** table showing all 6 configured alert rules (`Alert Name`, `Alert Type` badge, `Trigger Condition / Threshold`, and `Action Taken`) so they can see what triggers alerts and shutdowns at a glance.

**Why this priority**: Gives immediate visibility into active monitoring thresholds and actions directly inside the Alerts UI.

**Independent Test**: Can be tested by opening the **Alerts** tab in **Patoli MotoHub-dashboard** and verifying the read-only **Configured Alert Rules** section appears above **System & Application Alerts**, lists all 6 rules with matching `WARN`/`ERROR` badges, and adapts cleanly to Dark Mode and Light Mode.

**Acceptance Scenarios**:

1. **Given** a user opens the **Alerts** tab in **Patoli MotoHub-dashboard**, **When** the tab renders, **Then** a compact read-only **Configured Alert Rules** section appears above **System & Application Alerts** displaying **Alert Name**, **Alert Type** (`INFO`/`WARN`/`ERROR` badge), **Trigger Condition / Threshold**, and **Action Taken** for all 6 active alerts:
   - Low Battery Warning (`WARN`)
   - Low Battery Critical (`ERROR`)
   - High Temperature (`ERROR`)
   - CPU / Memory Warning (`WARN`)
   - CPU / Memory Critical (`ERROR`)
   - Cloudflared Start/Stop Failures (`WARN`)
2. **Given** the user toggles between Dark Mode and Light Mode, **When** the theme changes, **Then** the Configured Alert Rules section and badges respect the active theme cleanly.

---

### Edge Cases

- **Unavailable Temperature Telemetry**: On non-Android/desktop hosts where temperature fallback is `"N/A"`, temperature monitoring must ignore `"N/A"` and never trigger false thermal shutdowns.
- **Both CPU and RAM Exceed Threshold Simultaneously**: If both CPU and RAM cross `80%` (or `90%`) in the same check, the alert message includes both metrics and their respective percentages.
- **Duplicate Warning Suppression**: `CPU / Memory Warning` (`WARN`) suppresses duplicate warnings while usage remains in `80%..90%` until both CPU and RAM drop to `<= 80%`.
- **Telegram Disabled (`TELGRAM_BOT_ENABLE=false`)**: Per Constitution Principle VII, zero Telegram API calls are made while DB alert persistence and mandatory shutdowns still operate.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST monitor battery/device temperature (`temp_c`) and trigger an `ERROR` alert (dual-channel: `POST /api/alerts` + Telegram to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is true) plus mandatory device shutdown whenever valid temperature reaches or exceeds `45°C`.
- **FR-002**: System MUST monitor CPU usage percentage and RAM usage percentage and trigger a `WARN` alert (dual-channel, no shutdown) whenever either exceeds `80%` (and neither exceeds `90%`), naming the crossed metric(s) and current percentage(s), with duplicate suppression until recovery `<= 80%`.
- **FR-003**: System MUST trigger an `ERROR` alert (dual-channel, naming crossed metric(s) and percentage(s) and stating shutdown due to critical CPU/Memory usage) plus mandatory device shutdown whenever CPU or RAM usage exceeds `90%`.
- **FR-004**: Mandatory shutdowns at `>= 45°C` and `> 90%` CPU/RAM MUST execute even if database insertion or Telegram notification fails, with all channel failures logged gracefully.
- **FR-005**: The **Alerts** tab in **Patoli MotoHub-dashboard** MUST display a compact, read-only **Configured Alert Rules** section above **System & Application Alerts** showing **Alert Name**, **Alert Type** (styled badge), **Trigger Condition / Threshold**, and **Action Taken** for all 6 active alerts, matching existing styling and Dark/Light mode.

### Key Entities *(include if feature involves data)*

- **Configured Alert Rule**: Read-only UI metadata entry describing `alert_name`, `alert_type` (`INFO` | `WARN` | `ERROR`), `trigger_condition`, and `action_taken`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of simulated `>= 45°C` temperature events and `> 90%` CPU/RAM events attempt `ERROR` DB persistence + Telegram notification independently and execute mandatory shutdown even on DB/Telegram failure.
- **SC-002**: 100% of simulated `> 80%` (`<= 90%`) CPU/RAM events trigger a `WARN` alert naming the crossed metric(s) and percentage(s) without shutting down.
- **SC-003**: The **Alerts** tab renders the read-only **Configured Alert Rules** summary above **System & Application Alerts** with all 6 rules across both Dark and Light modes.

## Assumptions

- Temperature monitoring reuses `modules.system_info.get_battery()["temp_c"]` (ignoring `"N/A"` fallback) and RAM monitoring reuses `get_ram()["percent"]`; CPU usage percentage is read from `/proc/stat` (with safe fallback when unavailable).
- Existing `dispatch_alert()` and `execute_device_shutdown()` from `modules/battery_monitor.py` are reused for fault-isolated dual-channel alerting and mandatory shutdown.
- Documentation (`docs/features.md`, `docs/contributing.md`) will be updated alongside implementation per project governance.
