---

description: "Task list for Telegram Device Info Dashboard URLs implementation"
---

# Tasks: Telegram Device Info Dashboard URLs

**Input**: Design documents from `/specs/010-telegram-dashboard-urls/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/telegram-deviceinfo.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Dashboard URLs in Get Device Info Response (Priority: P1) 🎯 MVP

**Goal**: Append `Dashboard URLs` (`Device Monitor: http://<CurrentIP>:8080` and `Finance Status Tracker: http://<CurrentIP>:8080/finance-status`) to `format_device_info()` when a valid IPv4 address exists, or an unavailable notice when IPv4 is `"N/A"`/empty

**Independent Test**: `format_device_info()` returns both URLs for a mocked `192.168.1.42` IPv4 and returns an unavailable notice (no `http://N/A:8080`) when IPv4 is `"N/A"`

- [X] T001 [US1] Update `format_device_info()` in `modules/telegram_bot.py` to append the **Dashboard URLs** section (`http://<CurrentIP>:8080` and `http://<CurrentIP>:8080/finance-status`) when `ipv4` is valid, or `Unavailable (no active IPv4 address)` when `ipv4` is `"N/A"` or empty
- [X] T002 [P] [US1] Add unit tests in `tests/test_telegram_bot.py` verifying `format_device_info()` includes both Dashboard URLs for a valid IPv4 and omits malformed URLs when IPv4 is `"N/A"`

---

## Phase 2: Polish & Documentation Synchronization

**Purpose**: Synchronize project documentation per Constitution Principle VI and validate

- [X] T003 [P] Update `docs/features.md` under Telegram Bot Control (`/deviceinfo`) to note the included Dashboard URLs (`Device Monitor` and `Finance Status Tracker`)
- [ ] T004 Run `python -m unittest discover -s tests` and validate against `specs/010-telegram-dashboard-urls/quickstart.md`
