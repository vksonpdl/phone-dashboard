# Feature Specification: Torrent Completion Telegram Notification

**Feature Branch**: `026-torrent-completion-notification`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Add a Telegram notification feature for completed torrent downloads: Completion Trigger: When a torrent download finishes, send a Telegram message to the user specified by ALLOWED_USER_ID (using the existing BOT_TOKEN configuration) confirming that the download is complete. Message Contents: Include the following details in the Telegram message: Download status (e.g., "Download Completed"), File / torrent name, File size (in a human-readable format, e.g., MB or GB). Error Handling: Log any Telegram API failures gracefully without crashing or interrupting the torrent client or post-download process."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Completed Torrent Telegram Notification (Priority: P1)

An authorized user running the dashboard with Telegram enabled wants to receive an automatic Telegram notification as soon as a torrent download finishes so they know immediately what finished and how large it is without manually checking torrent status.

**Why this priority**: Automatic completion alerts with name, status, and human-readable size are the core value of this feature.

**Independent Test**: Can be tested by simulating a torrent transitioning to a completed state while Telegram mode is enabled and verifying that a message is sent to `ALLOWED_USER_ID` containing `"Download Completed"`, the torrent/file name, and a human-readable size (e.g., `MB` or `GB`).

**Acceptance Scenarios**:

1. **Given** Telegram features are enabled (`TELGRAM_BOT_ENABLE` is true) with valid `BOT_TOKEN` and `ALLOWED_USER_ID`, **When** a torrent download finishes, **Then** the system sends a Telegram message to `ALLOWED_USER_ID` containing `"Download Completed"`, the file/torrent name, and the human-readable file size (e.g., `MB` or `GB`).
2. **Given** a torrent completion notification has already been sent for a specific torrent, **When** subsequent status checks occur, **Then** the system does not send duplicate completion notifications for that same torrent.

---

### User Story 2 - Respect Disabled Mode & Graceful Error Handling (Priority: P2)

A user running the dashboard with Telegram disabled (`TELGRAM_BOT_ENABLE=false`), or experiencing a temporary Telegram outage, needs the torrent client and dashboard to remain completely unaffected—no Telegram calls when disabled, and no crashes or interruptions if sending a notification fails.

**Why this priority**: Preserves system stability and enforces project governance (Telegram Feature Gating) when Telegram is disabled or unreachable.

**Independent Test**: Can be tested by setting `TELGRAM_BOT_ENABLE=false` and verifying zero completion-notification background activity or Telegram messages occur, and by simulating a Telegram delivery failure on torrent completion and verifying the error is logged without interrupting torrent operations.

**Acceptance Scenarios**:

1. **Given** `TELGRAM_BOT_ENABLE=false`, **When** the application runs or a torrent completes, **Then** no Telegram notification monitoring runs, no Telegram messages are sent, and no Telegram credentials are required.
2. **Given** a torrent completes while Telegram delivery fails (e.g., network timeout or service error), **When** the notification attempt fails, **Then** the failure is logged gracefully without crashing or interrupting the torrent client or post-download process.

---

### Edge Cases

- **Pre-existing Completed Torrents at Startup**: Torrents that were already 100% complete before the application started should be recorded as already notified/known so startup does not spam notifications for old downloads.
- **Duplicate Notification Prevention**: Repeatedly observing the same completed torrent across checks must produce at most one completion notification per torrent.
- **Human-Readable Size Formatting**: Sizes should format cleanly across units (`B`, `KB`, `MB`, `GB`, `TB`) and fall back safely (e.g., `"Unknown"`) if size metadata is unavailable.
- **Transient Telegram Failures**: If sending the completion message fails, the error is logged and the application continues running normally.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When a torrent download transitions to a completed state and Telegram features are enabled, the system MUST send a Telegram message to `ALLOWED_USER_ID` using the configured `BOT_TOKEN`.
- **FR-002**: The completion notification message MUST include:
  - Download status (e.g., `"Download Completed"`)
  - File / torrent name
  - File size formatted in a human-readable unit (e.g., `MB` or `GB`)
- **FR-003**: The system MUST send at most one completion notification per completed torrent download (avoiding duplicate notifications on subsequent checks and avoiding re-notifying pre-existing completed torrents on startup).
- **FR-004**: If sending the Telegram notification fails, the system MUST log the error gracefully and MUST NOT crash or interrupt the torrent client, dashboard, or post-download process.
- **FR-005**: Per project governance (Telegram Feature Gating), when `TELGRAM_BOT_ENABLE` is `false` (or `0`/`no`/`off`), the torrent completion notification feature MUST remain completely disabled (no background monitoring threads, no Telegram API calls, and no Telegram credential requirements).

### Key Entities *(include if feature involves data)*

- **Torrent Completion Event**: Represents a newly completed torrent download with its identifier, name, human-readable size, and completion status.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of newly completed torrent downloads trigger exactly one Telegram message to `ALLOWED_USER_ID` containing the completion status, torrent name, and human-readable file size when Telegram is enabled.
- **SC-002**: When `TELGRAM_BOT_ENABLE=false`, 0 notification monitor threads start and 0 Telegram API calls are made.
- **SC-003**: 100% of simulated Telegram delivery failures are logged without crashing or interrupting torrent operations or the host application.

## Assumptions

- Torrent completion is detected either via periodic status monitoring of active torrents or a post-download hook, reusing the existing torrent status integration and Telegram bot configuration (`BOT_TOKEN`, `ALLOWED_USER_ID`, `TELGRAM_BOT_ENABLE`).
- Documentation (`docs/features.md`, `docs/contributing.md`) will be updated alongside implementation per project governance.
