---

description: "Task list for Torrent Completion Telegram Notification"
---

# Tasks: Torrent Completion Telegram Notification

**Input**: Design documents from `/specs/026-torrent-completion-notification/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/026-torrent-completion-notification/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/026-torrent-completion-notification/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/026-torrent-completion-notification/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/026-torrent-completion-notification/data-model.md), [torrent-completion-notification.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/026-torrent-completion-notification/contracts/torrent-completion-notification.md)

**Tests**: Unit tests are included per `SC-001`–`SC-003` and `plan.md` (`tests/test_torrent_notifier.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- Backend modules: `modules/` at repository root
- Tests: `tests/` at repository root
- Documentation: `docs/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize `modules/torrent_notifier.py` with stdlib imports and docstrings

- [X] T001 Create `modules/torrent_notifier.py` module skeleton with stdlib imports (`logging`, `threading`, `subprocess`) and `parse_torrent_list` import from `modules.torrents` in `modules/torrent_notifier.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core in-memory `NotifierState` and size/message formatting helpers

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Define in-memory `NotifierState` (`_notified_keys`, `_baseline_initialized`, `_monitor_lock`, `_monitor_thread`, `_stop_event`), `reset_notifier_state()`, `format_human_size(size_value)` (handling `B`/`KB`/`MB`/`GB`/`TB` or `"Unknown"` fallback), and `format_completion_message(name, size_text)` (including `"Download Completed"`, name, and size) in `modules/torrent_notifier.py`

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Completed Torrent Telegram Notification (Priority: P1) 🎯 MVP

**Goal**: Detect newly completed torrents (`done == "100%"`), baseline pre-existing completed torrents on startup, and send a single Telegram message to `ALLOWED_USER_ID` containing `"Download Completed"`, file/torrent name, and human-readable file size.

**Independent Test**: Simulate a torrent transitioning from `<100%` to `100%` across `check_and_notify_completed_torrents` calls and verify exactly one message containing `"Download Completed"`, the torrent name, and human-readable size is sent to `ALLOWED_USER_ID`.

### Implementation for User Story 1

- [X] T003 [US1] Implement `check_and_notify_completed_torrents(fetch_torrents_fn, send_fn)` with startup baseline (`_baseline_initialized`) and `(id, name)` deduplication in `modules/torrent_notifier.py`
- [X] T004 [US1] Implement `start_torrent_monitor(fetch_torrents_fn, send_fn, poll_interval_seconds=15)` and `stop_torrent_monitor(timeout=2.0)` with single-instance `_monitor_lock` guard in `modules/torrent_notifier.py`
- [X] T005 [US1] Wire `_fetch_torrents_for_notifier()` (`TRANSMISSION_REMOTE -l` + `parse_torrent_list`) and `_send_torrent_completion_message(text)` (`bot.send_message(ALLOWED_USER_ID, text, parse_mode="Markdown")`) into `init_bot()` in `modules/telegram_bot.py`
- [X] T006 [P] [US1] Add unit tests for completion detection, `"Download Completed"` + name + human-readable size formatting, startup baseline, and duplicate-notification suppression in `tests/test_torrent_notifier.py`

**Checkpoint**: User Story 1 is fully functional and independently testable (MVP ready)

---

## Phase 4: User Story 2 - Respect Disabled Mode & Graceful Error Handling (Priority: P2)

**Goal**: Ensure `TELGRAM_BOT_ENABLE=false` prevents starting the torrent completion monitor (per Constitution Principle VII), and ensure Telegram API or `transmission-remote` failures are logged gracefully without crashing or interrupting torrent operations.

**Independent Test**: Verify `init_bot()` with `TELGRAM_BOT_ENABLE=false` starts zero monitor threads and makes zero Telegram calls, and simulate `send_fn` and `fetch_torrents_fn` exceptions to confirm errors are logged without crashing.

### Implementation for User Story 2

- [X] T007 [US2] Ensure `check_and_notify_completed_torrents()` and `_run_monitor_loop()` catch and log exceptions from `fetch_torrents_fn()` and `send_fn()` gracefully without terminating the monitor thread in `modules/torrent_notifier.py`
- [X] T008 [US2] Verify `init_bot()` in `modules/telegram_bot.py` skips `start_torrent_monitor()` whenever `is_bot_enabled()` is `False` (`TELGRAM_BOT_ENABLE=false`) or `ALLOWED_USER_ID` is `None` in `modules/telegram_bot.py`
- [X] T009 [P] [US2] Add unit tests for `TELGRAM_BOT_ENABLE=false` gating, Telegram API send failure logging/resilience, and `transmission-remote` fetch failure resilience in `tests/test_torrent_notifier.py`

**Checkpoint**: Both User Stories 1 and 2 work independently and pass all tests

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T010 [P] Document the completed-torrent Telegram notification feature and `TELGRAM_BOT_ENABLE=false` gating in `docs/features.md` and `docs/contributing.md`
- [X] T011 Run `python -m unittest tests.test_torrent_notifier -v` and verify all tests pass with zero failures

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Starts immediately (`T001`)
- **Foundational (Phase 2)**: Depends on `T001` (`T002`) — blocks US1 and US2
- **User Story 1 (Phase 3)**: Depends on `T002` (`T003` -> `T004` -> `T005`, with `T006` parallelizable after `T004`)
- **User Story 2 (Phase 4)**: Depends on `T003`–`T005` (`T007`, `T008`, `T009`)
- **Polish (Phase 5)**: Depends on Phases 3 and 4 (`T010` parallelizable, `T011` final verification)

### Parallel Opportunities

- `T006` (`tests/test_torrent_notifier.py`) can be written in parallel with `T005` (`modules/telegram_bot.py`)
- `T009` (`tests/test_torrent_notifier.py`) can be written in parallel with `T008` (`modules/telegram_bot.py`)
- `T010` (`docs/features.md`, `docs/contributing.md`) can run in parallel before `T011`

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (`T001`) and Phase 2 (`T002`).
2. Complete Phase 3 (`T003`–`T006`) and verify User Story 1 independently.

### Incremental Delivery

1. Add Phase 4 (`T007`–`T009`) for `TELGRAM_BOT_ENABLE=false` gating and graceful error logging.
2. Complete Phase 5 (`T010`–`T011`) for documentation sync and final `unittest` verification.
