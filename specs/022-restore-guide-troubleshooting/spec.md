# Feature Specification: Restore Guide Restrict Troubleshooting

**Feature Branch**: `022-restore-guide-troubleshooting`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Update the DB Backup feature's generated restore_guide.txt file inside the backup ZIP archive to include a troubleshooting section for the invalid command \restrict error when restoring on older psql clients: Add a 'Troubleshooting' section at the end of restore_guide.txt that documents: Error (psql:<backup_file>.sql: error: invalid command \restrict), Cause (PostgreSQL version mismatch where newer pg_dump adds \restrict and \unrestrict security meta-commands that older psql clients do not recognize), Fix Option 1 (grep -vE '^\\(un)?restrict ' <backup_file>.sql > backup_clean.sql; psql -U <username> -d <new_database_name> -f backup_clean.sql), Fix Option 2 (grep -vE '^\\(un)?restrict ' <backup_file>.sql | psql -U <username> -d <new_database_name>), Alternative (Upgrade the local psql client to match the PostgreSQL version used to create the backup). Ensure <backup_file>.sql dynamically uses the actual dump filename generated for that backup ZIP."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Troubleshoot `\restrict` Meta-Command Errors in `restore_guide.txt` (Priority: P1)

A user restoring a DB Backup ZIP archive onto a system with an older PostgreSQL client needs `restore_guide.txt` to include a clear **Troubleshooting** section at the end documenting the `invalid command \restrict` error, its cause, and copy-pasteable fix commands using the exact dump filename from that backup archive.

**Why this priority**: Newer `pg_dump` versions emit `\restrict` / `\unrestrict` meta-commands that fail on older `psql` clients; having the exact remediation commands in `restore_guide.txt` prevents restore blockers.

**Independent Test**: Can be tested by generating a DB Backup ZIP and verifying `restore_guide.txt` ends with a **Troubleshooting** section containing the exact error, cause, Option 1 (`backup_clean.sql`), Option 2 (piped one-liner), upgrade alternative, and the dynamically substituted dump filename.

**Acceptance Scenarios**:

1. **Given** a backup ZIP archive is generated at timestamp `T`, **When** reading `restore_guide.txt` inside the ZIP, **Then** a **Troubleshooting** section appears at the end documenting `psql:<dump_filename>: error: invalid command \restrict`, the version-mismatch cause (`\restrict` and `\unrestrict`), Fix Option 1, Fix Option 2, and the `psql` upgrade alternative.
2. **Given** any backup timestamp, **When** inspecting the commands in the **Troubleshooting** section, **Then** `<backup_file>.sql` is dynamically populated with the actual dump filename generated for that backup ZIP (e.g., `backup_2026-12-18-10-42-05.sql`).

---

### Edge Cases

- **Filename Consistency**: The dump filename in the Troubleshooting section must match the actual `.sql` filename inside the ZIP archive and in the earlier restore steps.
- **Regex Escaping**: The `grep -vE '^\\(un)?restrict '` pattern in `restore_guide.txt` must preserve the literal `^\\(un)?restrict ` regex without Python string-escape corruption.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `restore_guide.txt` generated inside every DB Backup ZIP MUST end with a **Troubleshooting** section.
- **FR-002**: The **Troubleshooting** section MUST document:
  - **Error**: `psql:<dump_filename>: error: invalid command \restrict`
  - **Cause**: PostgreSQL version mismatch where a newer `pg_dump` adds `\restrict` and `\unrestrict` security meta-commands that older `psql` clients do not recognize.
  - **Fix (Option 1 - Clean file and restore)**:
    `grep -vE '^\\(un)?restrict ' <dump_filename> > backup_clean.sql`
    `psql -U <username> -d <new_database_name> -f backup_clean.sql`
  - **Fix (Option 2 - One-liner pipe without creating an extra file)**:
    `grep -vE '^\\(un)?restrict ' <dump_filename> | psql -U <username> -d <new_database_name>`
  - **Alternative**: Upgrade the local `psql` client to match the PostgreSQL version used to create the backup.
- **FR-003**: `<dump_filename>` MUST dynamically match the actual `.sql` dump filename generated for that backup ZIP.

### Key Entities *(include if feature involves data)*

- **Restore Guide (`restore_guide.txt`)**: Text file inside the backup ZIP containing step-by-step restore instructions followed by the **Troubleshooting** section.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of generated `restore_guide.txt` files include the complete **Troubleshooting** section at the end with the exact dynamic `.sql` dump filename and uncorrupted `grep -vE '^\\(un)?restrict '` commands.
- **SC-002**: Automated unit tests verify the dynamic filename, error string, both fix options, and upgrade alternative in `restore_guide.txt`.

## Assumptions

- Only `restore_guide.txt` generation and its unit tests/documentation need updating; backup archive structure and Telegram delivery remain unchanged.
