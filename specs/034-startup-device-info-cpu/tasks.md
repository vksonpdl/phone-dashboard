---

description: "Task list for Device Info CPU Usage & Startup Telegram Notification"
---

# Tasks: Device Info CPU Usage & Startup Telegram Notification

**Input**: Design documents from `/specs/034-startup-device-info-cpu/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/034-startup-device-info-cpu/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/034-startup-device-info-cpu/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/034-startup-device-info-cpu/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/034-startup-device-info-cpu/data-model.md)

**Tests**: Unit tests are included per `SC-001`–`SC-003` (`tests/test_system_info.py`, `tests/test_telegram_bot.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Include CPU Usage in Device Info Response (Priority: P1) 🎯 MVP

**Goal**: Include current CPU usage percentage (with safe `None` / `"N/A"` fallback) in `get_device()` (`/api/system`) and Telegram `format_device_info()`.

**Independent Test**: Verify `get_device()` includes `cpu_percent` and `format_device_info()` renders the CPU usage section cleanly.

### Implementation for User Story 1

- [X] T001 [US1] Include `"cpu_percent": get_cpu_percent()` in `get_device()` in `modules/system_info.py`
- [X] T002 [US1] Import `get_cpu_percent` and add the `CPU` usage line (showing `{cpu_percent}%` or `N/A`) inside `format_device_info()` in `modules/telegram_bot.py`
- [X] T003 [P] [US1] Add assertions for `cpu_percent` in `get_device()` and `/api/system` in `tests/test_system_info.py`, and for CPU usage in `format_device_info()` in `tests/test_telegram_bot.py`

**Checkpoint**: User Story 1 is functional and independently testable

---

## Phase 2: User Story 2 - Automatic Startup Telegram Notification with Device Info (Priority: P1)

**Goal**: Send a fault-tolerant startup Telegram message to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true) stating the application has started followed by the full Device Info summary (including CPU usage).

**Independent Test**: Verify `send_startup_device_info()` sends the startup + Device Info message when enabled, skips when `TELGRAM_BOT_ENABLE=false`, and logs errors gracefully without raising on Telegram failure.

### Implementation for User Story 2

- [X] T004 [US2] Implement `send_startup_device_info()` wrapped in `try/except Exception` logging gracefully and gated by `is_bot_enabled()` in `modules/telegram_bot.py`
- [X] T005 [US2] Call `send_startup_device_info()` in `app.py` (`if __name__ == "__main__":`) after background monitors initialize in `app.py`
- [X] T006 [P] [US2] Add unit tests for `send_startup_device_info()` (enabled success, `TELGRAM_BOT_ENABLE=false` gating, and graceful exception handling) in `tests/test_telegram_bot.py`

**Checkpoint**: Both user stories are complete and independently testable

---

## Phase 3: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T007 [P] Document CPU usage in Device Info and the startup Telegram notification in `docs/features.md`
- [X] T008 Run `python -m unittest tests.test_system_info tests.test_telegram_bot -v` and verify tests pass
