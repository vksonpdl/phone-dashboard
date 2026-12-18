# Implementation Plan: Telegram Bot DB Backup Action

**Branch**: `021-telegram-db-backup` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/021-telegram-db-backup/spec.md)

**Input**: Feature specification from `/specs/021-telegram-db-backup/spec.md`

## Summary

Add a **DB Backup** action (`DB Backup` menu button and `/dbbackup` command, restricted to `ALLOWED_USER_ID`) to `modules/telegram_bot.py`, backed by a dedicated `modules/db_backup.py` helper that:
1. Connects to PostgreSQL (reusing `modules/financial_status.py` connection configuration) to collect database name, schema name, PostgreSQL version, and per-table record counts.
2. Runs `pg_dump` (plain SQL format with `--no-owner --no-privileges --clean --if-exists`) into a temporary directory.
3. Generates `backup_summary.txt` and `restore_guide.txt`, compresses all three files into `YYYY-MM-DD-HH-MM-SS.zip`, validates against Telegram's 50 MB document limit, sends the ZIP via `bot.send_document`, reports any errors clearly, and always cleans up the temporary directory in a `finally` block.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: `pyTelegramBotAPI` (`telebot`), `psycopg`, standard library (`subprocess`, `tempfile`, `zipfile`, `shutil`, `datetime`, `unittest`)  
**External Tools**: `pg_dump` CLI (PostgreSQL client tools)  
**Storage**: PostgreSQL (read-only metadata + `pg_dump`); ephemeral temp files cleaned up immediately  
**Testing**: `python -m unittest discover -s tests` (mocking `pg_dump`, DB connection, and Telegram `bot.send_document`)  
**Target Platform**: Android (Termux) & Desktop (Windows/Linux/macOS)  
**Project Type**: Single-repo Flask + Telegram Bot Python application  
**Performance Goals**: On-demand backup completion in seconds for personal finance dataset  
**Constraints**: `ALLOWED_USER_ID` authorization; guaranteed temp cleanup; 50 MB Telegram limit check; docs synchronized (Constitution Principle VI)  
**Scale/Scope**: Personal PostgreSQL database

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — backup generation lives in `modules/db_backup.py` (no Blueprint required) and Telegram bot integration lives in `modules/telegram_bot.py`.
- **II. Zero-Dependency Frontend**: Pass — backend/Telegram-only feature.
- **III. Defensive System Access**: Pass — checks `shutil.which("pg_dump")`, validates DB availability, handles `subprocess` and Telegram upload errors gracefully, and cleans up temp directories in `finally`.
- **IV. Configuration Hygiene**: Pass — reuses existing PostgreSQL and Telegram environment variables; never puts DB passwords in `backup_summary.txt` or `restore_guide.txt`.
- **V. Verification & Simplicity**: Pass — uses standard library `zipfile` and `subprocess` with clear unit test mocks.
- **VI. Documentation Synchronization**: Pass — `docs/features.md`, `docs/contributing.md`, and `README.md` updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/021-telegram-db-backup/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── telegram-db-backup.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
├── db_backup.py                 # PostgreSQL pg_dump, metadata collection, summary/guide generation, ZIP packaging
└── telegram_bot.py              # Add "DB Backup" button, /dbbackup command, document delivery & cleanup

tests/
├── test_db_backup.py            # Unit tests for dump, summary/guide contents, ZIP naming, size check & cleanup
└── test_telegram_bot.py         # Unit tests for "DB Backup" / /dbbackup handler, auth, error reporting & cleanup

docs/
├── features.md                  # Document DB Backup Telegram bot action
└── contributing.md              # Note modules/db_backup.py in repository layout
README.md                        # Add DB Backup to Telegram Bot overview
```

**Structure Decision**: Place backup generation in `modules/db_backup.py` (without exposing a Flask Blueprint, so `app.py` auto-discovery skips it cleanly) and wire the user-facing action in `modules/telegram_bot.py`.

## Complexity Tracking

No constitution violations.
