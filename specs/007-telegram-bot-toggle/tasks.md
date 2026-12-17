---

description: "Task list for Telegram Bot Enable Flag implementation"
---

# Tasks: Telegram Bot Enable Flag

**Input**: Design documents from `/specs/007-telegram-bot-toggle/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/telegram-toggle-api.md`, `quickstart.md`

**Tests**: Unit tests in `tests/test_telegram_bot.py` are included to verify `TELGRAM_BOT_ENABLE` parsing, disabled laptop startup without credentials, default mobile behavior, and `/api/telegram/status`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Foundational

**Purpose**: Implement `TELGRAM_BOT_ENABLE` parsing helper before wiring startup behavior

- [X] T001 Implement `is_bot_enabled()` reading `TELGRAM_BOT_ENABLE` (default `"true"` when unset or empty; case-insensitive `"true"/"1"/"yes"/"on"` -> `True`, `"false"/"0"/"no"/"off"` -> `False`; raise `RuntimeError` on unrecognized values) in `modules/telegram_bot.py`
- [X] T002 [P] Create `tests/test_telegram_bot.py` unit test skeleton for `TELGRAM_BOT_ENABLE` flag behavior

---

## Phase 2: User Story 1 & User Story 2 - Default Mobile vs. Disabled Laptop Startup (Priority: P1 & P2) 🎯 MVP

**Goal**: Preserve default mobile startup (`TELGRAM_BOT_ENABLE` unset -> `true`) while skipping Telegram credential validation, `TeleBot` creation, handler registration, and polling when `TELGRAM_BOT_ENABLE=false`

**Independent Test**: Importing `modules/telegram_bot.py` with `TELGRAM_BOT_ENABLE=false` and no Telegram credentials succeeds with `_bot_started == False`; importing with `TELGRAM_BOT_ENABLE` unset defaults to enabled

- [X] T003 [US1] Guard `required_env(...)` lookups (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`), `TeleBot` instantiation, handler registration, and `init_bot()` inside `if is_bot_enabled():` so mobile defaults remain unchanged in `modules/telegram_bot.py`
- [X] T004 [US2] Lazy-import `telebot` inside the enabled branch so laptop environments work with `TELGRAM_BOT_ENABLE=false` even without Telegram credentials or `telebot` initialized in `modules/telegram_bot.py`
- [X] T005 [P] [US2] Add unit tests verifying `TELGRAM_BOT_ENABLE=false` (and `0`/`no`/`False`) skips credential checks and polling, while unset/empty defaults to `True` in `tests/test_telegram_bot.py`

---

## Phase 3: User Story 3 - Status Reporting & Invalid Flag Handling (Priority: P3)

**Goal**: Keep `GET /api/telegram/status` reachable and accurate (`running`, `enabled`) in both enabled and disabled modes, and test invalid flag values

**Independent Test**: `GET /api/telegram/status` returns `{"running": false, "enabled": false}` when disabled and `{"running": true, "enabled": true}` when enabled

- [X] T006 [US3] Update `@bp.get("/status")` in `modules/telegram_bot.py` to return `{"running": _bot_started, "enabled": is_bot_enabled()}`
- [X] T007 [P] [US3] Add unit tests for `GET /api/telegram/status` (disabled vs enabled) and invalid `TELGRAM_BOT_ENABLE` value raising `RuntimeError` in `tests/test_telegram_bot.py`

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Synchronize project documentation per Constitution Principle VI and validate

- [X] T008 [P] Update `README.md` Quickstart/Prerequisites to document `TELGRAM_BOT_ENABLE` (default `true` on mobile, set `false` on laptop)
- [X] T009 [P] Update `docs/features.md` and `docs/api.md` to document `TELGRAM_BOT_ENABLE` behavior and `/api/telegram/status` response fields
- [X] T010 [P] Update `docs/contributing.md` repository layout with `tests/test_telegram_bot.py`
- [ ] T011 Run `python -m unittest discover -s tests` and validate against `specs/007-telegram-bot-toggle/quickstart.md`
