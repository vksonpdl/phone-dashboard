# Implementation Plan: Restore Guide Restrict Troubleshooting

**Branch**: `022-restore-guide-troubleshooting` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/022-restore-guide-troubleshooting/spec.md)

**Input**: Feature specification from `/specs/022-restore-guide-troubleshooting/spec.md`

## Summary

Extend `_build_restore_guide()` in `modules/db_backup.py` to append a **Troubleshooting** section at the end of `restore_guide.txt` documenting the `psql:<dump_filename>: error: invalid command \restrict` error, its PostgreSQL version-mismatch cause (`\restrict` and `\unrestrict`), Fix Option 1 (`backup_clean.sql`), Fix Option 2 (piped one-liner), and the `psql` upgrade alternative, using the dynamic `dump_filename` generated for each backup ZIP; update `tests/test_db_backup.py` and `docs/features.md`.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: Standard library (`unittest`, `zipfile`)  
**Storage**: N/A (text generation inside existing backup ZIP)  
**Testing**: `python -m unittest discover -s tests`  
**Target Platform**: Android (Termux) & Desktop  
**Project Type**: Single-repo Python application  
**Performance Goals**: Negligible string generation overhead  
**Constraints**: Preserve literal `^\\(un)?restrict ` regex in generated text; docs synchronized (Constitution Principle VI)  
**Scale/Scope**: Single helper function update

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — change stays in `modules/db_backup.py`, `tests/test_db_backup.py`, and `docs/features.md`.
- **II. Zero-Dependency Frontend**: Pass — backend text generation only.
- **III. Defensive System Access**: Pass — no new system calls.
- **IV. Configuration Hygiene**: Pass — no new env vars or credentials.
- **V. Verification & Simplicity**: Pass — direct string append in `_build_restore_guide()` with exact unit assertions.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/022-restore-guide-troubleshooting/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── restore-guide-troubleshooting.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
└── db_backup.py                 # Append Troubleshooting section in _build_restore_guide()

tests/
└── test_db_backup.py            # Verify Troubleshooting section, dynamic dump filename & exact commands

docs/
└── features.md                  # Note \restrict troubleshooting in restore_guide.txt description
```

**Structure Decision**: Update `_build_restore_guide()` in `modules/db_backup.py` in place.

## Complexity Tracking

No constitution violations.
