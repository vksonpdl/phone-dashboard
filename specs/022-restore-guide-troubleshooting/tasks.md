---

description: "Task list for Restore Guide Restrict Troubleshooting implementation"
---

# Tasks: Restore Guide Restrict Troubleshooting

**Input**: Design documents from `/specs/022-restore-guide-troubleshooting/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/restore-guide-troubleshooting.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Troubleshoot `\restrict` Meta-Command Errors in `restore_guide.txt` (Priority: P1) 🎯 MVP

**Goal**: Append the **Troubleshooting** section to `restore_guide.txt` documenting `invalid command \restrict`, its version-mismatch cause, Option 1 (`backup_clean.sql`), Option 2 (piped one-liner), and the `psql` upgrade alternative using the dynamic `.sql` dump filename

**Independent Test**: `create_database_backup_zip()` generates `restore_guide.txt` ending with the **Troubleshooting** section containing the exact error, cause, both `grep -vE '^\\(un)?restrict '` commands with the dynamic dump filename, and the upgrade alternative

- [X] T001 [US1] Append the **Troubleshooting** section to `_build_restore_guide()` in `modules/db_backup.py` using raw/escaped strings for `^\\(un)?restrict ` and dynamic `dump_filename`
- [X] T002 [P] [US1] Update `tests/test_db_backup.py` to assert the **Troubleshooting** section, `psql:<dump_filename>: error: invalid command \restrict`, Option 1, Option 2, and upgrade alternative are present in `restore_guide.txt`

---

## Phase 2: Polish & Documentation Synchronization

**Purpose**: Synchronize documentation per Constitution Principle VI and validate

- [X] T003 [P] Update `docs/features.md` to note `\restrict` troubleshooting instructions in `restore_guide.txt`
- [ ] T004 Run `python -m unittest discover -s tests` and validate against `specs/022-restore-guide-troubleshooting/quickstart.md`
