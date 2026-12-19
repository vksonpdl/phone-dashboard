# Feature Specification: Telegram Cloudflare Quick Tunnel Management

**Feature Branch**: `030-telegram-cloudflared-tunnel`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Introduce two new Telegram bot actions (restricted to ALLOWED_USER_ID when TELGRAM_BOT_ENABLE is enabled) to manage temporary Cloudflare Quick Tunnels: Start cloudflared (stop any existing tunnel and cancel prior auto-stop timer, start cloudflared Quick Tunnel in background using configured allowed-mail env var, extract `https://<subdomain>.trycloudflare.com` URL and reply on Telegram with auto-terminate 1-hour note, schedule 1-hour auto-stop timer; on failure/timeout reply on Telegram with error and persist WARN alert without duplicate Telegram alert notification) and Stop cloudflared (check if running, stop and cancel 1-hour timer and confirm on Telegram, or report not currently running; on error reply on Telegram and persist WARN alert without duplicate Telegram alert notification)."

## Clarifications

### Session 2026-12-18

- Q: How should the `--allowed-mail` email address for `cloudflared` be configured? → A: Read from an environment variable (`CLOUDFLARED_ALLOWED_MAIL`) like `BOT_TOKEN`, with no email address hardcoded anywhere in code or documentation.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Start Temporary Cloudflare Quick Tunnel via Telegram (Priority: P1)

An authorized user (`ALLOWED_USER_ID`) wants to trigger **Start cloudflared** from Telegram to expose the local dashboard temporarily over a Cloudflare Quick Tunnel, receive the generated `https://<subdomain>.trycloudflare.com` URL directly in Telegram with a 1-hour auto-termination notice, and have any prior tunnel cleanly replaced.

**Why this priority**: Starting the tunnel on demand and receiving the public URL in Telegram is the primary remote-access capability.

**Independent Test**: Can be tested by invoking the **Start cloudflared** action as `ALLOWED_USER_ID` (with `CLOUDFLARED_ALLOWED_MAIL` configured and mocked tunnel output containing a `trycloudflare.com` URL) and verifying that any existing tunnel/timer is stopped first, the new tunnel runs in the background with `--allowed-mail <CLOUDFLARED_ALLOWED_MAIL>`, a 1-hour auto-stop timer is scheduled, and the Telegram reply contains the `trycloudflare.com` URL and 1-hour note.

**Acceptance Scenarios**:

1. **Given** Telegram bot mode is enabled (`TELGRAM_BOT_ENABLE` is true), `CLOUDFLARED_ALLOWED_MAIL` is configured, and no tunnel is running, **When** `ALLOWED_USER_ID` triggers **Start cloudflared**, **Then** the system starts `cloudflared tunnel --url http://localhost:8080 --allowed-mail <CLOUDFLARED_ALLOWED_MAIL>` in the background, extracts the `https://<subdomain>.trycloudflare.com` URL from its logs, schedules a 1-hour auto-stop timer, and replies on Telegram with the URL and a note that it will auto-terminate after 1 hour.
2. **Given** a `cloudflared` tunnel and 1-hour auto-stop timer are already active, **When** `ALLOWED_USER_ID` triggers **Start cloudflared**, **Then** the existing tunnel is terminated cleanly and its previous timer is cancelled before starting the new tunnel and scheduling a fresh 1-hour timer.
3. **Given** `cloudflared` fails to start (including missing `CLOUDFLARED_ALLOWED_MAIL` configuration) or no `trycloudflare.com` URL is extracted within the startup timeout, **When** the failure occurs, **Then** the bot replies once on Telegram with a clear error message, records a `WARN` alert in the `alerts` table (via `POST /api/alerts` or internal alert persistence), and does NOT send a duplicate Telegram alert notification.

---

### User Story 2 - Stop Cloudflare Quick Tunnel & 1-Hour Auto-Stop Lifecycle (Priority: P2)

An authorized user (`ALLOWED_USER_ID`) wants to trigger **Stop cloudflared** from Telegram to shut down an active tunnel early (cancelling the 1-hour timer) or see a clear message if none is running, and wants the tunnel to auto-terminate automatically after 1 hour if left running.

**Why this priority**: Ensures temporary tunnels can be closed on demand and never stay exposed indefinitely.

**Independent Test**: Can be tested by triggering **Stop cloudflared** when a tunnel is running (verifying termination, timer cancellation, and confirmation reply), triggering it when no tunnel is running (verifying `"not currently running"` reply), and simulating a stop failure (verifying single Telegram error reply + `WARN` alert DB insert without duplicate Telegram alert).

**Acceptance Scenarios**:

1. **Given** a `cloudflared` tunnel is running, **When** `ALLOWED_USER_ID` triggers **Stop cloudflared**, **Then** the process is terminated, the active 1-hour auto-stop timer is cancelled, and Telegram confirms that `cloudflared` has been stopped.
2. **Given** no `cloudflared` tunnel is running, **When** `ALLOWED_USER_ID` triggers **Stop cloudflared**, **Then** Telegram replies that `cloudflared` is not currently running.
3. **Given** checking or stopping `cloudflared` raises an error, **When** the error occurs, **Then** Telegram replies once with a clear error message, a `WARN` alert is persisted in the `alerts` table, and no duplicate Telegram alert notification is sent.
4. **Given** a tunnel has been running for 1 hour (`3600` seconds), **When** the auto-stop timer fires, **Then** the tunnel is terminated automatically (and the user may be notified on Telegram that it auto-stopped).

---

### User Story 3 - Authorization & Telegram Feature Gating (Priority: P3)

Unauthorized Telegram users must be silently ignored, and when `TELGRAM_BOT_ENABLE=false` no Telegram tunnel handlers or timers may run.

**Why this priority**: Enforces security and Constitution Principle VII (Telegram Feature Gating).

**Independent Test**: Can be tested by sending **Start cloudflared** / **Stop cloudflared** from an unauthorized user ID (ignored) and verifying `TELGRAM_BOT_ENABLE=false` prevents bot/tunnel handler initialization.

**Acceptance Scenarios**:

1. **Given** an unauthorized Telegram user sends **Start cloudflared** or **Stop cloudflared**, **When** authorization is checked, **Then** the request is silently ignored.
2. **Given** `TELGRAM_BOT_ENABLE=false`, **When** the application starts, **Then** no Telegram bot polling or tunnel actions are active.

---

### Edge Cases

- **Missing `CLOUDFLARED_ALLOWED_MAIL`**: If `CLOUDFLARED_ALLOWED_MAIL` is unset or empty, **Start cloudflared** fails cleanly with a clear Telegram error message and logs a `WARN` alert without hardcoding any fallback email.
- **Missing `cloudflared` Binary**: If `cloudflared` is not installed/found on `PATH`, **Start cloudflared** cleans up, replies with a clear error message on Telegram, and persists a `WARN` alert without duplicate Telegram notification.
- **Process Exits Early Before URL**: If `cloudflared` exits before printing a `trycloudflare.com` URL, startup stops waiting immediately, reports the failure on Telegram, and logs a `WARN` alert in the database.
- **Database Alert Persistence Failure**: If persisting the `WARN` alert fails during a tunnel start/stop error, the failure is logged gracefully without crashing the Telegram bot or preventing the direct Telegram error reply.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide **Start cloudflared** and **Stop cloudflared** Telegram actions (commands and keyboard buttons) restricted to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled.
- **FR-002**: **Start cloudflared** MUST read the `--allowed-mail` address from environment configuration (`CLOUDFLARED_ALLOWED_MAIL`, never hardcoded in code or documentation), cleanly terminate any currently running `cloudflared` tunnel process and cancel any active auto-stop timer, and launch a new background tunnel targeting `http://localhost:8080` with `--allowed-mail <CLOUDFLARED_ALLOWED_MAIL>`.
- **FR-003**: **Start cloudflared** MUST capture tunnel output logs, extract the generated `https://<subdomain>.trycloudflare.com` URL within a startup timeout, reply to `ALLOWED_USER_ID` on Telegram with the URL and a 1-hour auto-termination notice, and schedule a 1-hour (`3600`-second) timer to auto-stop the tunnel.
- **FR-004**: **Stop cloudflared** MUST check whether a `cloudflared` tunnel process is running; if running, terminate it, cancel the 1-hour timer, and reply with confirmation; if not running, reply that `cloudflared` is not currently running.
- **FR-005**: If starting, checking, or stopping `cloudflared` fails (or URL extraction times out), the system MUST reply once to `ALLOWED_USER_ID` with a clear error message and persist a `WARN` alert record (`alert_type = "WARN"`) in the `alerts` table without triggering a separate Telegram alert notification.
- **FR-006**: Per Constitution Principle VII (Telegram Feature Gating), all Telegram tunnel actions and timers MUST remain inactive when `TELGRAM_BOT_ENABLE=false`.

### Key Entities *(include if feature involves data)*

- **Tunnel Session**: Runtime state representing the active `cloudflared` background process, extracted `trycloudflare.com` URL, and active 1-hour auto-stop timer.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of valid **Start cloudflared** invocations replace any prior tunnel, pass `--allowed-mail` from `CLOUDFLARED_ALLOWED_MAIL` (with zero hardcoded emails), extract the `trycloudflare.com` URL, reply with the URL + 1-hour notice, and schedule the 1-hour auto-stop timer.
- **SC-002**: 100% of **Stop cloudflared** invocations stop active tunnels and cancel timers (or report not running when idle).
- **SC-003**: 100% of start/stop failures send exactly one direct Telegram error reply and persist a `WARN` alert record to `alerts` without sending a duplicate Telegram alert notification.

## Assumptions

- `cloudflared` is available on the host system `PATH` (or configurable via `CLOUDFLARED_BIN` for testing/custom paths).
- Target local URL is `http://localhost:8080`, and `CLOUDFLARED_ALLOWED_MAIL` is provided via environment configuration (such as `.env` alongside `BOT_TOKEN`).
- Documentation (`docs/features.md`, `docs/api.md`, `docs/contributing.md`) will document `CLOUDFLARED_ALLOWED_MAIL` without hardcoding any email address.
