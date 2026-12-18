# Implementation Plan: Updater Confirmation Popup & Migration Cleanup

**Branch**: `018-updater-confirm-and-cleanup` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/018-updater-confirm-and-cleanup/spec.md)

**Input**: Feature specification from `/specs/018-updater-confirm-and-cleanup/spec.md`

## Summary

1. Add a reusable, accessible in-page confirmation modal (`#updater-confirm-modal`) to **Finance Summary Updater** in `static/finance-status.{html,css,js}` with **Confirm** and **Cancel** buttons, gating **Add Record**, **Edit (Save)**, and **Delete** operations after input validation and aborting cleanly on **Cancel**, backdrop click, or `Escape`.
2. Remove the completed `Fixed` → `Emergency Fund` migration script (`migrations/migrate_fixed_to_emergency_fund.py`), its startup import/call in `app.py`, its dedicated unit test (`tests/test_migrations.py`), and obsolete migration references in `docs/features.md` and `docs/contributing.md`.

## Technical Context

**Language/Version**: HTML5, CSS3, Vanilla ES6+ JavaScript (frontend); Python 3.11+ / Flask (backend & tests)  
**Primary Dependencies**: Flask, standard library (`unittest`), zero external frontend libraries  
**Storage**: PostgreSQL (unchanged)  
**Testing**: `python -m unittest discover -s tests`  
**Target Platform**: Android (Termux) & Desktop browsers  
**Project Type**: Single-repo Flask web application + SPA  
**Performance Goals**: Instant modal open/close; faster startup by removing obsolete migration hook  
**Constraints**: Zero external frontend libraries (Constitution Principle II); documentation synchronized in same change (Constitution Principle VI)  
**Scale/Scope**: Single-user personal finance dashboard

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — changes stay cleanly scoped to `static/finance-status.{html,css,js}`, `app.py`, `migrations/`, `tests/`, and `docs/`.
- **II. Zero-Dependency Frontend**: Pass — uses a single reusable vanilla HTML/CSS/JS modal dialog (`requestConfirmation()`).
- **III. Defensive System Access**: Pass — no new OS/system calls.
- **IV. Configuration Hygiene**: Pass — no new environment variables or secrets.
- **V. Verification & Simplicity**: Pass — removes dead one-time migration code and adds one shared `requestConfirmation()` helper for all 3 updater actions.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` and `docs/contributing.md` updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/018-updater-confirm-and-cleanup/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── updater-confirm-and-cleanup.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
app.py                                      # Remove run_migration import & startup call
migrations/                                 # Remove migrate_fixed_to_emergency_fund.py (and empty package if unused)
static/
├── finance-status.html                     # Add #updater-confirm-modal markup
├── finance-status.css                      # Add modal backdrop/dialog/button styles
└── finance-status.js                       # Add requestConfirmation() and wire Add/Edit(Save)/Delete
tests/
├── test_finance_status_ui.py               # Assert confirmation modal elements in /finance-status
└── test_migrations.py                      # Remove obsolete migration test file
docs/
├── features.md                             # Document confirmation popup; remove Fixed migration note
└── contributing.md                         # Remove migrate_fixed_to_emergency_fund.py from tree
```

**Structure Decision**: Modify existing SPA, app entrypoint, tests, and docs in place; delete obsolete migration artifacts.

## Complexity Tracking

No constitution violations.
