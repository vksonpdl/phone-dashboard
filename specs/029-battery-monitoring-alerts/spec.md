# Feature Specification: Battery Monitoring Alerts & Auto-Shutdown

**Feature Branch**: `029-battery-monitoring-alerts`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Create two new battery monitoring alerts following the application's alerting workflow (database insert + Telegram notification): Low Battery Warning Alert (alert_type = WARN): Trigger condition: Battery percentage drops below 35% (or 30%). Database & Notification: Insert a record into the alerts table by calling the appropriate alert method/API (POST /api/alerts) with alert_type = 'WARN'. Send a Telegram notification to ALLOWED_USER_ID (when TELGRAM_BOT_ENABLE is true, using the existing BOT_TOKEN configuration). Message content: Include the current battery percentage and explicitly warn that the device will be switched off automatically if the battery level reaches 25%. Device Shutdown Due to Low Battery Alert (alert_type = ERROR): Trigger condition: Battery percentage drops below 25%. Database & Notification: Insert a record into the alerts table by calling the appropriate alert method/API (POST /api/alerts) with alert_type = 'ERROR'. Send a Telegram notification to ALLOWED_USER_ID (when TELGRAM_BOT_ENABLE is true) stating that the device is shutting down due to low battery to prevent battery drain. Mandatory Shutdown: Execute the device shutdown command after attempting the alert insert and Telegram notification. Shutting down the device is mandatory and must proceed even if the database insert or the Telegram notification fails (wrap both in error handling so any failure is logged gracefully without blocking the shutdown)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Low Battery Warning Alert (WARN) (Priority: P1)

An authorized user running the dashboard on a battery-powered device wants to be alerted automatically—both in the Alerts log and via Telegram (when enabled)—when the battery drops below 35% while discharging, warning them of the current battery percentage and that the device will automatically shut down at 25%.

**Why this priority**: Early warning gives the user time to plug in a charger before forced shutdown occurs.

**Independent Test**: Can be tested by simulating battery telemetry dropping below 35% (e.g., 32%, not charging) and verifying that a `WARN` alert is persisted via the Alerts API, a Telegram notification is sent to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true) containing the battery percentage and the 25% auto-shutdown warning, and repeated checks at 31% do not spam duplicate warnings.

**Acceptance Scenarios**:

1. **Given** the device is discharging and battery percentage drops below `35%` (and is at or above `25%`), **When** battery monitoring runs, **Then** a `WARN` alert is recorded in the `alerts` table via `POST /api/alerts` and (if `TELGRAM_BOT_ENABLE` is true) a Telegram message is sent to `ALLOWED_USER_ID` containing the current battery percentage and warning that the device will switch off automatically at `25%`.
2. **Given** a `WARN` alert has already been sent for the current low-battery episode, **When** subsequent battery checks remain below `35%` (and at/above `25%`), **Then** no duplicate `WARN` alerts are sent unless the battery recovers above `35%` or begins charging.

---

### User Story 2 - Critical Low Battery Shutdown Alert & Mandatory Shutdown (ERROR) (Priority: P1)

An authorized user needs the device to automatically record an `ERROR` alert, notify them on Telegram (when enabled), and execute a mandatory device shutdown when battery drops below 25% to prevent deep battery drain—even if the database or Telegram is unreachable.

**Why this priority**: Protects the device battery from deep-discharge damage and guarantees shutdown executes regardless of network or database availability.

**Independent Test**: Can be tested by simulating battery telemetry dropping below 25% (e.g., 24%, not charging) under normal conditions, DB-failure conditions, and Telegram-failure conditions, verifying that the `ERROR` alert and Telegram shutdown message are attempted independently and the shutdown command always executes.

**Acceptance Scenarios**:

1. **Given** the device is discharging and battery percentage drops below `25%`, **When** battery monitoring runs, **Then** an `ERROR` alert is recorded via `POST /api/alerts`, a Telegram message stating the device is shutting down due to low battery to prevent battery drain is sent to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true), and the device shutdown command executes.
2. **Given** battery percentage drops below `25%` while the database insert or Telegram notification fails, **When** the alert workflow runs, **Then** failures are logged gracefully and the mandatory device shutdown command still executes without being blocked.

---

### User Story 3 - Dual-Channel Fault Isolation & Safe Environment Fallbacks (Priority: P2)

A user running the dashboard in non-Android/desktop environments (where battery telemetry is unavailable) or with `TELGRAM_BOT_ENABLE=false` needs the monitor to avoid false shutdowns and respect Telegram gating and dual-channel fault isolation.

**Why this priority**: Prevents accidental shutdowns on desktop/test hosts and enforces Constitution Principles III, VII, and IX.

**Independent Test**: Can be tested by simulating unavailable battery telemetry (`status = "Unknown"`), charging state (`is_charging = true`), and `TELGRAM_BOT_ENABLE=false`, verifying no alerts or shutdowns trigger on unavailable/charging states and zero Telegram calls occur when disabled.

**Acceptance Scenarios**:

1. **Given** `TELGRAM_BOT_ENABLE=false`, **When** a `WARN` or `ERROR` battery alert triggers, **Then** the alert is still persisted to the `alerts` table (and shutdown still runs if `< 25%`), while zero Telegram API calls are made.
2. **Given** battery telemetry is unavailable (e.g., desktop fallback `status = "Unknown"`) or the device is charging, **When** battery monitoring runs, **Then** neither low-battery alerts nor device shutdown are triggered.

---

### Edge Cases

- **Unavailable Battery Telemetry**: On hosts without battery hardware files, fallback telemetry reports `0%` with `status = "Unknown"`; monitoring must ignore unavailable readings so it never triggers false low-battery alerts or shutdowns.
- **Charging Device**: If the device is plugged in and charging (`is_charging = true`), low-battery alerts and auto-shutdown should not trigger.
- **DB Failure vs. Telegram Failure**: Each channel (`POST /api/alerts` and Telegram `send_message`) runs inside independent error handling so one failure never prevents the other or blocks mandatory shutdown.
- **Duplicate Warning Suppression**: Warning alert state resets once battery rises above the warning threshold or starts charging.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST periodically monitor device battery level and charging/availability status.
- **FR-002**: When valid battery telemetry indicates the device is not charging and battery percentage drops below `35%` (warning threshold, while `>= 25%`), system MUST trigger a `WARN` alert following the dual-channel alerting workflow (persisting via `POST /api/alerts` and sending a Telegram message to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled) that includes the current battery percentage and warns that the device will switch off automatically if battery reaches `25%`.
- **FR-003**: When valid battery telemetry indicates the device is not charging and battery percentage drops below `25%`, system MUST trigger an `ERROR` alert following the dual-channel alerting workflow (persisting via `POST /api/alerts` and sending a Telegram message to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled) stating that the device is shutting down due to low battery to prevent battery drain.
- **FR-004**: After attempting the `ERROR` alert persistence and Telegram notification at `< 25%`, system MUST execute the mandatory device shutdown command even if database insertion or Telegram notification fails.
- **FR-005**: Per Constitution Principle IX (Dual-Channel Alerting & Fault Isolation) and Principle VII (Telegram Feature Gating), database persistence and Telegram notification MUST execute independently with graceful error logging, and Telegram notifications MUST be skipped when `TELGRAM_BOT_ENABLE=false`.
- **FR-006**: System MUST suppress duplicate `WARN` alerts while battery remains in the warning band (`25%..34%`) until battery recovers above `35%` or begins charging, and MUST NOT trigger alerts or shutdown when battery telemetry is unavailable (`status = "Unknown"`) or while charging.

### Key Entities *(include if feature involves data)*

- **Battery Alert Event**: Represents a threshold transition (`WARN` `< 35%`, `ERROR` `< 25%`) containing `alert_type`, `alert_message`, battery level, and charging state.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of simulated discharging battery drops below `35%` (`>= 25%`) record one `WARN` alert in `alerts` and (when Telegram is enabled) send a Telegram warning containing the battery percentage and `25%` shutdown notice.
- **SC-002**: 100% of simulated discharging battery drops below `25%` attempt the `ERROR` alert and Telegram shutdown notice independently and execute the mandatory shutdown command—even when DB or Telegram fails.
- **SC-003**: 0 false alerts or shutdowns occur when battery telemetry is unavailable (`status = "Unknown"`) or charging, and 0 Telegram calls occur when `TELGRAM_BOT_ENABLE=false`.

## Assumptions

- `35%` is used as the default warning threshold (with `25%` as the mandatory shutdown threshold); thresholds can be overridden via environment variables if needed.
- Device shutdown uses a safe platform-appropriate command (e.g., `su -c "reboot -p"` or `svc power shutdown` on Android/Termux, configurable via environment variable for testing/host compatibility).
- Documentation (`docs/features.md`, `docs/api.md`, `docs/contributing.md`) will be updated alongside implementation per project governance.
