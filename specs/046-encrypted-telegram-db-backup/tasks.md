---

description: "Task list for Encrypted Telegram DB Backup Archive"
---

# Tasks: Encrypted Telegram DB Backup Archive

**Input**: Design documents from `/specs/046-encrypted-telegram-db-backup/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/telegram-db-backup.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup & Dependencies

- [X] T001 Install `pyzipper` in the active Python environment and verify existing `tests.test_db_backup` baseline in `tests/test_db_backup.py`
- [X] T002 [P] Create/update `requirements.txt` and `README.md` to document `pyzipper` alongside existing Python dependencies (`Flask`, `Flask-Login`, `Flask-WTF`, `pyTelegramBotAPI`, `psycopg[binary]`, `requests`)

---

## Phase 2: User Story 1 & 2 - Encrypted Backup ZIP, Missing-Token Abort & Telegram Delivery (Priority: P1) 🎯 MVP

- [X] T003 [US1] Update `create_database_backup_zip()` in `modules/db_backup.py` to read `os.environ.get("FINANCE_API_TOKEN", "").strip()`, raise `DatabaseBackupError` immediately if empty/unset (before creating dumps or ZIPs), and encrypt the backup `.zip` using `pyzipper.AESZipFile` (`WZ_AES`, fallback to `7z`/`zip` CLI if needed, never unencrypted) with `try...finally` temp cleanup on failure
- [X] T004 [US2] Update `handle_db_backup()` in `modules/telegram_bot.py` so the Telegram document caption states the backup is encrypted with `FINANCE_API_TOKEN` (without exposing the token value), errors are reported cleanly without sending unencrypted archives, and `cleanup_backup_dir(temp_dir)` always runs in `finally`

---

## Phase 3: User Story 3 - Verification & Telegram Actions Tab Sync (Priority: P2)

- [X] T005 [P] [US3] Update the `/dbbackup` / **DB Backup** entry in the **Telegram Actions** tab of `static/index.html` to document `FINANCE_API_TOKEN` ZIP encryption and missing-token abort behavior (Constitution Principle X)
- [X] T006 [US3] Update `tests/test_db_backup.py` to test: (a) encrypted `.zip` cannot be extracted without `FINANCE_API_TOKEN` or with a wrong password, (b) extraction with `FINANCE_API_TOKEN` restores intact dump/summary/guide, (c) missing/empty `FINANCE_API_TOKEN` aborts before packaging/sending, (d) `handle_db_backup()` sends encrypted caption without exposing the secret and cleans up `temp_dir` on both success and upload failure

---

## Phase 4: Polish & Cross-Cutting Concerns

- [X] T007 Run `tests.test_db_backup` and `tests.test_telegram_actions_ui` (if present) and verify all tests pass
