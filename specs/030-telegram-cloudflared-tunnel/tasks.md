---

description: "Task list for Telegram Cloudflare Quick Tunnel Management"
---

# Tasks: Telegram Cloudflare Quick Tunnel Management

**Input**: Design documents from `/specs/030-telegram-cloudflared-tunnel/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/030-telegram-cloudflared-tunnel/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/030-telegram-cloudflared-tunnel/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/030-telegram-cloudflared-tunnel/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/030-telegram-cloudflared-tunnel/data-model.md), [cloudflared-tunnel.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/030-telegram-cloudflared-tunnel/contracts/cloudflared-tunnel.md)

**Tests**: Unit tests are included per `SC-001`–`SC-003` (`tests/test_cloudflared_tunnel.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize `modules/cloudflared_tunnel.py` module skeleton

- [X] T001 Create `modules/cloudflared_tunnel.py` with stdlib imports (`logging`, `os`, `re`, `subprocess`, `threading`), `CloudflaredError`, and runtime state (`_tunnel_lock`, `_tunnel_proc`, `_auto_stop_timer`, `_tunnel_url`) in `modules/cloudflared_tunnel.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Process/timer cleanup helpers and URL extraction regex

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Implement `_cancel_timer_locked()`, `_terminate_process(proc)`, and `reset_tunnel_state()` helpers in `modules/cloudflared_tunnel.py`

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Start Temporary Cloudflare Quick Tunnel via Telegram (Priority: P1) 🎯 MVP

**Goal**: Terminate any existing tunnel/timer, read `CLOUDFLARED_ALLOWED_MAIL` from env config, start `cloudflared tunnel --url http://localhost:8080 --allowed-mail <CLOUDFLARED_ALLOWED_MAIL>` in the background, extract the `https://<subdomain>.trycloudflare.com` URL, schedule a 1-hour auto-stop timer, reply on Telegram with the URL + 1-hour note, and handle start failures with a single Telegram error reply + `WARN` DB alert.

**Independent Test**: Mock `subprocess.Popen` output with a `trycloudflare.com` URL and verify replacement of prior tunnels, URL extraction, 1-hour timer scheduling, Telegram reply, and `WARN` DB alert on failure without duplicate Telegram alert.

### Implementation for User Story 1

- [X] T003 [US1] Implement `start_cloudflared_tunnel(startup_timeout=None, auto_stop_seconds=None, on_auto_stop=None)` reading `CLOUDFLARED_ALLOWED_MAIL` from environment config (raising `CloudflaredError` if unset/empty), replacing prior tunnels, extracting `trycloudflare.com` URL via reader thread, and scheduling 1-hour `threading.Timer` in `modules/cloudflared_tunnel.py`
- [X] T004 [US1] Add `"Start cloudflared"` keyboard button, `/startcloudflared` + `"Start cloudflared"` handlers, and failure helper persisting `WARN` alert via `_persist_alert_via_api("WARN", ...)` without duplicate Telegram alert in `modules/telegram_bot.py`
- [X] T005 [P] [US1] Add unit tests for tunnel start, prior-tunnel replacement, URL extraction, 1-hour timer scheduling, and start failure (`WARN` DB alert + single Telegram reply) in `tests/test_cloudflared_tunnel.py`

**Checkpoint**: User Story 1 is functional and independently testable (MVP ready)

---

## Phase 4: User Story 2 - Stop Cloudflare Quick Tunnel & 1-Hour Auto-Stop Lifecycle (Priority: P2)

**Goal**: Check if `cloudflared` is running, stop it and cancel the 1-hour timer (or report not currently running), auto-stop after 1 hour, and handle stop failures with a single Telegram error reply + `WARN` DB alert.

**Independent Test**: Trigger **Stop cloudflared** when running and when idle, simulate a stop exception, and verify 1-hour timer callback terminates the process.

### Implementation for User Story 2

- [X] T006 [US2] Implement `stop_cloudflared_tunnel()` and `is_tunnel_running()` in `modules/cloudflared_tunnel.py`
- [X] T007 [US2] Add `"Stop cloudflared"` keyboard button and `/stopcloudflared` + `"Stop cloudflared"` handlers (including idle response and `WARN` DB alert on stop failure without duplicate Telegram alert) in `modules/telegram_bot.py`
- [X] T008 [P] [US2] Add unit tests for stopping an active tunnel, idle `"not currently running"` reply, 1-hour auto-stop callback, and stop failure (`WARN` DB alert + single Telegram reply) in `tests/test_cloudflared_tunnel.py`

**Checkpoint**: User Stories 1 and 2 work independently

---

## Phase 5: User Story 3 - Authorization & Telegram Feature Gating (Priority: P3)

**Goal**: Restrict **Start cloudflared** and **Stop cloudflared** to `ALLOWED_USER_ID` and ensure `TELGRAM_BOT_ENABLE=false` keeps all handlers and timers disabled.

**Independent Test**: Send tunnel commands from an unauthorized user ID (ignored) and verify `TELGRAM_BOT_ENABLE=false` disables bot/tunnel handlers.

### Implementation for User Story 3

- [X] T009 [US3] Verify `is_authorized(message)` guards both `handle_start_cloudflared` and `handle_stop_cloudflared` and `is_bot_enabled()` gates registration in `modules/telegram_bot.py`
- [X] T010 [P] [US3] Add unit tests for unauthorized user rejection and `TELGRAM_BOT_ENABLE=false` gating in `tests/test_cloudflared_tunnel.py`

**Checkpoint**: All user stories are independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T011 [P] Document `/startcloudflared` (**Start cloudflared**), `/stopcloudflared` (**Stop cloudflared**), `CLOUDFLARED_ALLOWED_MAIL` env var (no hardcoded email), 1-hour auto-stop, and `WARN` alert logging in `docs/features.md`, `docs/api.md`, and `docs/contributing.md`
- [X] T012 Run `python -m unittest tests.test_cloudflared_tunnel -v` and verify all tests pass
