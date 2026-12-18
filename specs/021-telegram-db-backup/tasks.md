---

description: "Task list for Telegram Bot DB Backup Action implementation"
---

# Tasks: Telegram Bot DB Backup Action

**Input**: Design documents from `/specs/021-telegram-db-backup/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/telegram-db-backup.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Generate Timestamped PostgreSQL Backup Package via Telegram (Priority: P1) 🎯 MVP

**Goal**: Generate a `YYYY-MM-DD-HH-MM-SS.zip` backup archive containing a restorable PostgreSQL `.sql` dump, `backup_summary.txt`, and `restore_guide.txt`

**Independent Test**: `create_database_backup_zip()` produces `YYYY-MM-DD-HH-MM-SS.zip` containing the `.sql` dump, `backup_summary.txt` (timestamp, DB, schema, version, dump format, per-table counts), and `restore_guide.txt`

- [X] T001 [US1] Implement `modules/db_backup.py` to collect PostgreSQL metadata (`current_database()`, `current_schema()`, `version()`, per-table record counts), run `pg_dump --format=plain --no-owner --no-privileges --clean --if-exists`, write `backup_summary.txt` and `restore_guide.txt`, and package all 3 files into `YYYY-MM-DD-HH-MM-SS.zip` in a temp directory
- [X] T002 [P] [US1] Add unit tests in `tests/test_db_backup.py` covering `YYYY-MM-DD-HH-MM-SS.zip` naming, 3 archive entries, `backup_summary.txt` & `restore_guide.txt` content, and missing `pg_dump` / DB failure errors

---

## Phase 2: User Story 2 - Deliver Backup via Telegram with Error Handling & Cleanup (Priority: P2)

**Goal**: Expose **DB Backup** / `/dbbackup` in the Telegram bot, validate the 50 MB Telegram attachment limit, send the ZIP via `bot.send_document`, report errors clearly, and always clean up temp files

**Independent Test**: Triggering `DB Backup` or `/dbbackup` sends the ZIP via `bot.send_document` for authorized users, reports clear errors on failures or >50 MB files, and deletes the temp directory in all cases

- [X] T003 [US2] Add 50 MB Telegram attachment size validation (`TELEGRAM_MAX_DOCUMENT_BYTES = 50 * 1024 * 1024`) and temp-directory cleanup helper in `modules/db_backup.py`
- [X] T004 [US2] Add `DB Backup` menu button, `/dbbackup` command registration, and `ALLOWED_USER_ID`-gated `handle_db_backup()` in `modules/telegram_bot.py` using `try...finally` temp cleanup and graceful error reporting
- [X] T005 [P] [US2] Add unit tests in `tests/test_telegram_bot.py` verifying `DB Backup` / `/dbbackup` auth, `bot.send_document` delivery, error reporting on failure/oversize, and guaranteed temp cleanup

---

## Phase 3: Polish & Documentation Synchronization

**Purpose**: Synchronize documentation per Constitution Principle VI and validate

- [X] T006 [P] Update `docs/features.md`, `docs/contributing.md`, and `README.md` to document the **DB Backup** Telegram bot action and `modules/db_backup.py`
- [ ] T007 Run `python -m unittest discover -s tests` and validate against `specs/021-telegram-db-backup/quickstart.md`
