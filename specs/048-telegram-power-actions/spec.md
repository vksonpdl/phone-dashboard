# Feature Specification: Telegram Device Shut Down & Restart Actions

**Feature Branch**: `048-telegram-power-actions`

**Created**: 2026-12-21

**Status**: Draft

**Access-Control Classification**: `Login Required: No` (Public Patoli MotoHub Telegram Actions reference tab documentation update only; power execution occurs exclusively through Telegram restricted to the authorized Telegram user/chat ID)

**Input**: User description: "Add two new power-management actions—Device Shut Down and Device Restart—to the Telegram bot and Telegram Actions controls in the Patoli MotoHub application, requiring an explicit two-step confirmation before executing the system power command."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Two-Step Confirmed Device Shut Down & Restart in Telegram (Priority: P1)

As the authorized Patoli MotoHub owner using Telegram, I want **Device Shut Down** (`/shutdown`) and **Device Restart** (`/restart`) options on the Telegram bot keyboard that require a two-step confirmation (inline Confirm / Cancel buttons with a short expiry) before executing the system power command, so I can safely power off or reboot the device remotely without accidental execution.

**Why this priority**: Remote power management is critical for headless device maintenance, and two-step confirmation prevents accidental downtime.

**Independent Test**: As an authorized user, trigger **Device Shut Down** or **Device Restart** in Telegram, verify the bot replies with an explicit warning and inline Confirm/Cancel buttons without executing any power command yet; tap **Confirm** and verify the bot sends a final status message ("Shutting down system now..." / "Restarting system now...") before invoking the OS power command.

**Acceptance Scenarios**:

1. **Given** an authorized user selects **Device Shut Down** (`/shutdown`) or **Device Restart** (`/restart`) in Telegram, **When** the request is received, **Then** no OS power command is executed immediately and the bot replies with a warning message and inline Confirm / Cancel buttons (`⚠️ Confirm Shut Down` / `❌ Cancel` or `🔄 Confirm Restart` / `❌ Cancel`), storing a short-lived pending confirmation state (expiring in 45 seconds).
2. **Given** a valid, unexpired pending confirmation exists for the authorized user, **When** the user taps the matching Confirm button, **Then** the bot immediately sends a final acknowledgment message ("Shutting down system now..." or "Restarting system now...") and executes the OS shutdown or restart command cleanly.
3. **Given** the user taps Cancel, sends any other command/message while a confirmation is pending, or waits past the 45-second timeout before confirming, **When** evaluated, **Then** the pending action is aborted/cleared, no OS power command runs, and the user is notified of cancellation/expiry.

---

### User Story 2 - Authorization & Failure Handling (Priority: P1)

As the Patoli MotoHub owner, I want unauthorized Telegram users/chats to be completely blocked from initiating or confirming Device Shut Down or Device Restart, and I want root/command failures caught, logged, and reported cleanly in Telegram.

**Why this priority**: Prevents unauthorized power control and provides clear diagnostics if root privileges are unavailable.

**Independent Test**: Send `/shutdown`, `/restart`, or a confirmation callback from an unauthorized user/chat ID and confirm it is ignored/rejected without creating state or running OS commands; simulate a failed `tsu` power command and confirm the error is logged and reported cleanly in Telegram.

**Acceptance Scenarios**:

1. **Given** an unauthorized Telegram user or chat ID sends `/shutdown`, `/restart`, or a power confirmation callback, **When** checked by authorization, **Then** the request is rejected and no pending state or OS command is executed.
2. **Given** the confirmed OS power command fails or root permission is denied, **When** execution completes with an error, **Then** the initiation, confirmation, and failure result are logged and an error message is sent to Telegram.

---

### User Story 3 - Telegram Actions Tab Synchronization (Priority: P2)

As a Patoli MotoHub dashboard user, I want the **Telegram Actions** tab in `static/index.html` updated to document **Device Shut Down** (`/shutdown`) and **Device Restart** (`/restart`) along with their two-step confirmation flow, per Constitution Principle X.

**Why this priority**: Keeps the in-app Telegram Actions reference synchronized with bot capabilities.

**Independent Test**: Inspect the **Telegram Actions** tab in `static/index.html` and confirm both `Device Shut Down` (`/shutdown`) and `Device Restart` (`/restart`) are documented with their confirmation requirement.

**Acceptance Scenarios**:

1. **Given** a user views the **Telegram Actions** tab on Patoli MotoHub, **When** reading the Bot Commands / Interactive Actions table, **Then** both `/shutdown` / **Device Shut Down** and `/restart` / **Device Restart** are listed with their two-step confirmation behavior.

### Edge Cases

- What happens if a user taps an expired Confirm button after 45 seconds? The pending state is cleared, no power command runs, and the bot replies that the confirmation expired.
- What happens if a user taps Confirm for `shutdown` when the pending state is `restart` (or vice versa)? Mismatched action callbacks are rejected without executing any power command.
- What happens if `tsu` is unavailable or returns a non-zero exit code? The failure is logged and reported to Telegram without crashing the bot process.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Telegram bot MUST expose **Device Shut Down** (`/shutdown`) and **Device Restart** (`/restart`) in the main menu keyboard and command/text handlers, strictly gated by `TELGRAM_BOT_ENABLE` and authorized user/chat checks (`ALLOWED_USER_ID` / `TELEGRAM_CHAT_ID` when configured).
- **FR-002**: Selecting **Device Shut Down** or **Device Restart** MUST NOT execute the OS power command immediately; it MUST store a short-lived pending confirmation state (45-second TTL) tied to the authorized chat/user and requested action, and reply with inline Confirm (`⚠️ Confirm Shut Down` / `🔄 Confirm Restart`) and Cancel (`❌ Cancel`) buttons.
- **FR-003**: Tapping Cancel, sending any other command/text while a confirmation is pending, or attempting to confirm after the 45-second TTL expires MUST abort and clear the pending confirmation without executing any OS power command, and notify the user.
- **FR-004**: Confirming a valid pending action MUST immediately send a final Telegram message ("Shutting down system now..." or "Restarting system now...") before invoking the OS power command.
- **FR-005**: Power commands MUST reuse/align with the existing Termux/Android root execution helpers (`tsu -c "svc power shutdown"` / fallback `tsu -c "reboot -p"` for shutdown; `tsu -c "svc power reboot"` / fallback `tsu -c "reboot"` for restart) with graceful error reporting on failure.
- **FR-006**: Every initiation, confirmation, cancellation/expiry, and execution result MUST be logged in application logs.
- **FR-007**: The **Telegram Actions** tab in `static/index.html` MUST be updated in the same change to document **Device Shut Down** (`/shutdown`) and **Device Restart** (`/restart`) per Constitution Principle X.

### Key Entities *(include if feature involves data)*

- **Pending Power Confirmation**: Short-lived in-memory state (`action`: `"shutdown"` | `"restart"`, `chat_id`, `expires_at`) protected by a thread lock.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of **Device Shut Down** and **Device Restart** requests require explicit inline Confirm before any OS power command runs.
- **SC-002**: 100% of Cancel actions, intervening commands, and expired confirmations (>45s) abort safely with zero OS power calls.
- **SC-003**: 100% of unauthorized user/chat attempts to initiate or confirm power actions are blocked.
- **SC-004**: Confirmed actions always send the final Telegram notice prior to executing the OS command, log all lifecycle events, and are documented in `static/index.html`.

## Assumptions

- `ALLOWED_USER_ID` is the primary authorized Telegram user/chat ID already used across `modules/telegram_bot.py`; if `TELEGRAM_CHAT_ID` is also set in the environment, authorization continues enforcing the configured authorized ID cleanly.
- Existing `modules/system_actions.py` (or `modules/battery_monitor.py`) power-execution helpers can be reused or extended so shutdown/restart commands stay DRY across the codebase.
