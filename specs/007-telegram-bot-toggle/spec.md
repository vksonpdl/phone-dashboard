# Feature Specification: Telegram Bot Enable Flag

**Feature Branch**: `007-telegram-bot-toggle`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "I will be running this app from both mobile and laptop ! i want to have a flag added (TELGRAM_BOT_ENABLE) with default value as true so that while running in my laptop i can set it as false and the telebgram bot should not run if I'm running this app in Laptop. since the default value is true i should be able to run this app from mobile without specifying the new flag"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Run on Mobile With Default Enabled Behavior (Priority: P1)

A user runs the Phone Dashboard on their mobile device without setting the new `TELGRAM_BOT_ENABLE` flag and expects the Telegram bot to start and operate exactly as it does today.

**Why this priority**: Preserving existing mobile behavior with zero configuration changes is essential so existing mobile deployments continue working seamlessly.

**Independent Test**: Can be fully tested by starting the application with `TELGRAM_BOT_ENABLE` unset (and valid Telegram credentials configured) and verifying the Telegram bot starts normally.

**Acceptance Scenarios**:

1. **Given** `TELGRAM_BOT_ENABLE` is not set in the environment, **When** the application starts on mobile, **Then** `TELGRAM_BOT_ENABLE` defaults to `true` and the Telegram bot listener starts automatically.
2. **Given** `TELGRAM_BOT_ENABLE` is explicitly set to `true` (case-insensitive), **When** the application starts, **Then** the Telegram bot listener starts automatically.

---

### User Story 2 - Disable Telegram Bot on Laptop (Priority: P2)

A user runs the Phone Dashboard on their laptop (for development or testing other features) with `TELGRAM_BOT_ENABLE` set to `false`, and expects the Telegram bot not to start or require Telegram bot credentials, while all other dashboard features remain operational.

**Why this priority**: Running the dashboard on a laptop alongside a live mobile instance would cause duplicate Telegram polling conflicts or startup failures if Telegram credentials are not set on the laptop.

**Independent Test**: Can be fully tested by starting the application with `TELGRAM_BOT_ENABLE=false` (even without Telegram bot credentials set) and verifying the application starts cleanly, other dashboard features work, and the Telegram bot does not run.

**Acceptance Scenarios**:

1. **Given** `TELGRAM_BOT_ENABLE` is set to `false`, **When** the application starts on a laptop, **Then** the Telegram bot listener does not start and no Telegram polling occurs.
2. **Given** `TELGRAM_BOT_ENABLE` is set to `false` and Telegram bot credentials (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`) are omitted, **When** the application starts, **Then** startup succeeds without error and all other dashboard capabilities remain available.

---

### User Story 3 - Status Reporting & Predictable Flag Parsing (Priority: P3)

An operator or automated check queries the Telegram bot status or supplies common boolean representations (such as `false`, `False`, `FALSE`, `0`, `no`) and receives consistent, predictable behavior.

**Why this priority**: Consistent status reporting and forgiving boolean parsing prevent subtle misconfigurations across different operating systems and shell environments.

**Independent Test**: Can be tested by querying the Telegram bot status while `TELGRAM_BOT_ENABLE=false` and verifying it reports not running (`running: false`), and by testing case-insensitive boolean values.

**Acceptance Scenarios**:

1. **Given** the application was started with `TELGRAM_BOT_ENABLE=false`, **When** the Telegram bot status is queried, **Then** it reports that the bot is not running (`false`).
2. **Given** `TELGRAM_BOT_ENABLE` is set with mixed casing (e.g., `False` or `TRUE`), **When** the application evaluates the flag, **Then** it interprets the value case-insensitively.

---

### Edge Cases

- What happens when `TELGRAM_BOT_ENABLE` is set to an empty string or whitespace? It should fall back to the default (`true`) so an empty unset-like value behaves consistently with an omitted variable.
- What happens when `TELGRAM_BOT_ENABLE=false` and Telegram credentials are absent? The application must not fail startup due to missing Telegram-only configuration.
- What happens when `TELGRAM_BOT_ENABLE` is set to an unrecognized non-boolean string (e.g., `"maybe"`)? The system should either fall back safely to the default or reject with a clear configuration message rather than silently misbehaving.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST support an environment flag named `TELGRAM_BOT_ENABLE` that controls whether the Telegram bot listener is initialized and started.
- **FR-002**: When `TELGRAM_BOT_ENABLE` is omitted (or empty), the system MUST default its value to `true` so mobile deployments require no additional configuration.
- **FR-003**: When `TELGRAM_BOT_ENABLE` evaluates to `false` (case-insensitive, e.g., `false`, `0`, `no`), the system MUST NOT initialize or start the Telegram bot listener.
- **FR-004**: When `TELGRAM_BOT_ENABLE` evaluates to `false`, the system MUST NOT require Telegram-bot-only configuration (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`) to start the rest of the application.
- **FR-005**: When `TELGRAM_BOT_ENABLE` evaluates to `false`, the Telegram bot status check MUST remain reachable and report that the bot is not running (`running: false`).
- **FR-006**: When `TELGRAM_BOT_ENABLE` evaluates to `true`, the system MUST preserve existing behavior (validating required Telegram configuration and starting the bot listener).

### Key Entities

- **Bot Enable Flag (`TELGRAM_BOT_ENABLE`)**: Runtime configuration toggle defaulting to `true` that governs whether the Telegram bot subsystem activates on application startup.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Mobile users can start the application with zero changes to their existing startup environment and have the Telegram bot active 100% of the time when `TELGRAM_BOT_ENABLE` is unset.
- **SC-002**: Laptop users setting `TELGRAM_BOT_ENABLE=false` can start the full dashboard in 100% of attempts without setting Telegram credentials and with zero Telegram bot polling activity.
- **SC-003**: Querying the Telegram bot status accurately reflects the active (`true`) or disabled (`false`) state in 100% of cases.

## Assumptions

- The exact environment variable name `TELGRAM_BOT_ENABLE` requested by the user will be used as-is.
- Existing Telegram credentials (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`) remain required whenever `TELGRAM_BOT_ENABLE` is `true` (or omitted).
- Consistent with Project Constitution Principle VI (Documentation Synchronization), implementing this feature will require reviewing and updating `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md` to document `TELGRAM_BOT_ENABLE`.
