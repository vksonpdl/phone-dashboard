# Feature Specification: Telegram Bot DB Backup Action

**Feature Branch**: `021-telegram-db-backup`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Update the Telegram Bot Actions with a new database backup feature: New 'DB Backup' Bot Action: Add a new 'DB Backup' action to the Telegram bot to generate a full backup of the PostgreSQL database so it can be downloaded and restored to any new PostgreSQL instance/database. ZIP Archive Naming and Contents: Compress the backup package into a ZIP file named YYYY-MM-DD-HH-MM-SS.zip containing: the PostgreSQL database dump file compatible with restoring to a new database, a backup_summary.txt file (date/time, database name, schema name, record count for each table, PostgreSQL version, dump format), and a restore_guide.txt file with step-by-step instructions on creating a new database and restoring the dump. Deliver via Telegram: Send the generated ZIP file directly as a document attachment in Telegram, handle and report errors gracefully (e.g., if backup generation, compression, or Telegram upload fails or exceeds attachment size limit), and clean up temporary local backup files after sending."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate Timestamped PostgreSQL Backup Package via Telegram (Priority: P1)

An authorized Telegram user triggers the **DB Backup** action in the Telegram bot to create a complete, self-contained backup of the PostgreSQL database packaged in a `YYYY-MM-DD-HH-MM-SS.zip` archive containing the database dump, `backup_summary.txt`, and `restore_guide.txt`.

**Why this priority**: Producing a valid, restorable dump along with metadata and restore instructions is the core value of the backup feature.

**Independent Test**: Can be tested by triggering the **DB Backup** action and verifying a `YYYY-MM-DD-HH-MM-SS.zip` archive is produced containing a valid PostgreSQL dump file, `backup_summary.txt` (with timestamp, database name, schema name, per-table record counts, PostgreSQL version, and dump format), and `restore_guide.txt` (with step-by-step database creation and restore commands).

**Acceptance Scenarios**:

1. **Given** the Telegram bot menu or command list is opened by the authorized user, **When** viewing available actions, **Then** a **DB Backup** action is available alongside existing bot actions.
2. **Given** a reachable PostgreSQL database, **When** the authorized user triggers **DB Backup**, **Then** the system generates a full PostgreSQL dump, collects table record counts and server metadata, writes `backup_summary.txt` and `restore_guide.txt`, and packages all three files into `YYYY-MM-DD-HH-MM-SS.zip`.

---

### User Story 2 - Deliver Backup via Telegram with Error Handling & Cleanup (Priority: P2)

The authorized user receives the generated backup ZIP directly in Telegram as a downloadable document attachment, receives a clear error message if anything fails (such as database unavailability or exceeding Telegram's file size limit), and temporary local backup files are always removed after delivery or failure.

**Why this priority**: Reliable delivery, clear failure feedback, and guaranteed local disk cleanup prevent silent failures and storage leaks on mobile/Termux devices.

**Independent Test**: Can be tested by verifying the ZIP is sent as a Telegram document attachment, verifying temporary files are deleted after both successful sends and simulated failures, and verifying oversized/failed backups report a clear error message to the user.

**Acceptance Scenarios**:

1. **Given** the backup ZIP is generated within Telegram's bot upload limit, **When** delivery runs, **Then** the bot sends `YYYY-MM-DD-HH-MM-SS.zip` as a Telegram document attachment and removes all temporary local files afterward.
2. **Given** backup generation, compression, size check, or Telegram upload fails, **When** the error is handled, **Then** the bot replies with a clear error message describing what failed and still cleans up any temporary local files.

---

### Edge Cases

- **Unauthorized Telegram User**: Messages/callbacks from any user ID other than `ALLOWED_USER_ID` are silently ignored, consistent with all other Telegram bot actions.
- **Database Unconfigured or Unreachable**: If PostgreSQL connection details are missing or the database is unreachable, the bot reports a clear error without crashing the polling thread.
- **Missing Dump Utility / Oversized Archive**: If the dump tool fails or the resulting ZIP exceeds Telegram's bot document size limit (50 MB), the bot reports the specific reason and deletes temporary files.
- **Empty Database Tables**: If tables exist with `0` rows, `backup_summary.txt` still lists each table with count `0` and the backup succeeds.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST expose a **DB Backup** action in the Telegram bot (inline menu button and command) restricted to `ALLOWED_USER_ID`.
- **FR-002**: Triggering **DB Backup** MUST generate a full PostgreSQL dump restorable to a new PostgreSQL database.
- **FR-003**: System MUST package the backup into a ZIP file named `YYYY-MM-DD-HH-MM-SS.zip` containing:
  1. The PostgreSQL dump file
  2. `backup_summary.txt` (backup date/time, database name, schema name, record count per table, PostgreSQL version, dump format)
  3. `restore_guide.txt` (step-by-step instructions to create a new database and restore the included dump file)
- **FR-004**: System MUST send the ZIP file to the authorized user as a Telegram document attachment.
- **FR-005**: System MUST handle and report errors gracefully (DB unavailable, dump error, ZIP size exceeding Telegram's 50 MB bot limit, or upload failure) and MUST clean up all temporary local backup files in a guaranteed cleanup step.

### Key Entities *(include if feature involves data)*

- **Backup Archive**: Temporary `YYYY-MM-DD-HH-MM-SS.zip` package containing the dump file, `backup_summary.txt`, and `restore_guide.txt`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Triggering **DB Backup** delivers a valid `YYYY-MM-DD-HH-MM-SS.zip` document containing all 3 required files to the authorized Telegram chat.
- **SC-002**: 100% of temporary backup files/directories are removed after completion or failure, leaving zero leftover backup artifacts on disk.
- **SC-003**: Simulated failures (DB unavailable, dump failure, oversized archive, upload error) report clear error messages without crashing the bot, and all automated tests pass.

## Assumptions

- Plain SQL dump (`pg_dump` plain/SQL format, or pure-Python SQL dump fallback when `pg_dump` binary is unavailable? Wait — let's plan `pg_dump` as primary and check availability cleanly during planning) produces a `.sql` dump file compatible with `psql` / `pg_restore` on any new PostgreSQL instance.
- Telegram's standard Bot API `sendDocument` size limit is 50 MB (`50 * 1024 * 1024` bytes).
- Documentation (`docs/features.md`, `README.md`) will be updated alongside implementation per project governance.
