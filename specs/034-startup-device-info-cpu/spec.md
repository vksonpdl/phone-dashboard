# Feature Specification: Device Info CPU Usage & Startup Telegram Notification

**Feature Branch**: `034-startup-device-info-cpu`

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "Implement the following two updates to the Device Info response and application startup flow: Device Info Response Enhancement: Update the existing Device Info response (used by both the API/dashboard and Telegram bot command, if shared) to include the current CPU usage percentage. Application Startup Telegram Notification: Once the Flask application finishes starting up and initializes its services, automatically send a Telegram message to ALLOWED_USER_ID (when TELGRAM_BOT_ENABLE is true, using the existing BOT_TOKEN configuration). Message content: State that the application has started, followed by the full current Device Info summary (including the newly added CPU usage). Error handling: Wrap the startup Telegram call in a try/except block so that if Telegram is unreachable or fails to send, the error is logged gracefully without crashing or blocking the Flask application startup."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Include CPU Usage in Device Info Response (Priority: P1)

An authorized user querying Device Info (via the API/dashboard or Telegram `/deviceinfo` / **Get Device Info** command) wants to see the current CPU usage percentage alongside model, IP, battery, storage, and RAM so they get a complete health snapshot in one place.

**Why this priority**: Both the startup notification and manual `/deviceinfo` checks depend on the enhanced Device Info summary containing CPU usage.

**Independent Test**: Can be tested by calling the Device Info data provider, the `/api/system` endpoint, and the Telegram Device Info formatter, verifying that current CPU usage percentage (or safe `"N/A"` fallback when unavailable) is included.

**Acceptance Scenarios**:

1. **Given** CPU telemetry is available, **When** Device Info is requested via the API or Telegram `/deviceinfo` command, **Then** the response includes the current CPU usage percentage.
2. **Given** CPU telemetry is unavailable on a host environment, **When** Device Info is requested, **Then** CPU usage falls back safely to `"N/A"` (or `null` in structured JSON) without raising an error.

---

### User Story 2 - Automatic Startup Telegram Notification with Device Info (Priority: P1)

An authorized user wants the application to automatically send a Telegram message to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true) as soon as startup and service initialization complete, stating that the application has started and including the full Device Info summary (with CPU usage), while never crashing or blocking startup if Telegram fails.

**Why this priority**: Immediately confirms when the device/server comes online (e.g., after a reboot) and reports its initial IP and health metrics.

**Independent Test**: Can be tested by invoking startup notification with Telegram enabled (verifying `ALLOWED_USER_ID` receives a startup message + full Device Info including CPU usage), with Telegram disabled (`TELGRAM_BOT_ENABLE=false` -> zero calls), and with a simulated Telegram send exception (verifying error is logged and startup continues).

**Acceptance Scenarios**:

1. **Given** `TELGRAM_BOT_ENABLE` is true with valid `BOT_TOKEN` and `ALLOWED_USER_ID`, **When** the application finishes initializing its services on startup, **Then** it sends a Telegram message to `ALLOWED_USER_ID` stating the application has started followed by the full current Device Info summary (including CPU usage).
2. **Given** `TELGRAM_BOT_ENABLE=false`, **When** the application starts, **Then** zero Telegram startup notifications are sent and no Telegram credentials are required.
3. **Given** Telegram is unreachable or raises an error during startup notification, **When** sending fails, **Then** the error is logged gracefully and application startup proceeds normally without crashing or blocking.

---

### Edge Cases

- **Unavailable CPU Telemetry**: On Windows or restricted hosts without `/proc/stat`, CPU usage displays `"N/A"` in the Telegram summary and `null` in structured JSON without breaking startup.
- **Telegram Failure on Startup**: Network timeouts or invalid bot tokens during startup notification are caught and logged without preventing the web server from starting.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The shared Device Info response (used by `/api/system` and Telegram Device Info) MUST include the current CPU usage percentage (with safe fallback when unavailable).
- **FR-002**: Upon application startup after services initialize, when `TELGRAM_BOT_ENABLE` is true, the system MUST send a Telegram message to `ALLOWED_USER_ID` (using `BOT_TOKEN`) stating that the application has started followed by the full current Device Info summary (including CPU usage).
- **FR-003**: Startup Telegram notification MUST be wrapped in error handling (`try/except`) so any Telegram failure is logged gracefully without crashing or blocking application startup.
- **FR-004**: Per Constitution Principle VII (Telegram Feature Gating), when `TELGRAM_BOT_ENABLE=false`, no startup Telegram notification may be attempted.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of Device Info API and Telegram `/deviceinfo` responses include CPU usage (or safe fallback).
- **SC-002**: 100% of enabled application startups send one Telegram startup message containing the startup notice and full Device Info summary to `ALLOWED_USER_ID`, while 0 Telegram calls occur when `TELGRAM_BOT_ENABLE=false`.
- **SC-003**: 100% of simulated Telegram startup send failures are logged gracefully without raising unhandled exceptions or blocking startup.

## Assumptions

- Reuses `get_cpu_percent()` and `get_device()` in `modules/system_info.py` and `format_device_info()` in `modules/telegram_bot.py`.
- Documentation (`docs/features.md`, `docs/api.md`) will be updated alongside implementation per project governance.
