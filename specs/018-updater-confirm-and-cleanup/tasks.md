---

description: "Task list for Updater Confirmation Popup & Migration Cleanup implementation"
---

# Tasks: Updater Confirmation Popup & Migration Cleanup

**Input**: Design documents from `/specs/018-updater-confirm-and-cleanup/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/updater-confirm-and-cleanup.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Confirmation Popup for Finance Summary Updater Actions (Priority: P1) 🎯 MVP

**Goal**: Display a confirmation popup with **Confirm** and **Cancel** buttons before executing **Add Record**, **Edit (Save)**, or **Delete** in **Finance Summary Updater**

**Independent Test**: Triggering Add Record, Edit (Save), or Delete in **Finance Summary Updater** opens `#updater-confirm-modal`; clicking **Cancel** aborts without changes, while clicking **Confirm** completes the operation and refreshes both views

- [X] T001 [US1] Add `#updater-confirm-modal` (`role="dialog"`, `#updater-confirm-title`, `#updater-confirm-message`, `#updater-confirm-btn`, `#updater-cancel-btn`) markup in `static/finance-status.html`
- [X] T002 [P] [US1] Add `.modal-backdrop`, `.modal-dialog`, `.modal-title`, `.modal-message`, and `.modal-actions` styling in `static/finance-status.css`
- [X] T003 [P] [US1] Implement `requestConfirmation()` (`Promise<boolean>`) with **Confirm**, **Cancel**, backdrop click, and `Escape` dismissal, and wire it into `updaterAddForm` submit, `handleUpdateRecord()`, and `handleDeleteRecord()` in `static/finance-status.js`
- [X] T004 [P] [US1] Update `tests/test_finance_status_ui.py` to assert `updater-confirm-modal`, `updater-confirm-btn`, and `updater-cancel-btn` are present in `GET /finance-status`

---

## Phase 2: User Story 2 - Remove Completed Fixed Fund-Type Migration Script (Priority: P2)

**Goal**: Remove the completed `Fixed` → `Emergency Fund` startup migration script, its startup call, and its obsolete migration tests

**Independent Test**: `app.py` starts without importing or calling `migrate_fixed_to_emergency_fund.py`, and the obsolete migration script and test file are removed

- [X] T005 [P] [US2] Remove `from migrations.migrate_fixed_to_emergency_fund import run_migration` and the `run_migration()` startup call in `app.py`
- [X] T006 [P] [US2] Delete `migrations/migrate_fixed_to_emergency_fund.py` (and `migrations/__init__.py` if `migrations/` has no remaining modules)
- [X] T007 [P] [US2] Delete obsolete migration test file `tests/test_migrations.py`

---

## Phase 3: Polish & Documentation Synchronization

**Purpose**: Synchronize documentation per Constitution Principle VI and validate

- [X] T008 [P] Update `docs/features.md` and `docs/contributing.md` to document the **Finance Summary Updater** confirmation popup and remove obsolete `migrate_fixed_to_emergency_fund.py` references
- [ ] T009 Run `python -m unittest discover -s tests` and validate against `specs/018-updater-confirm-and-cleanup/quickstart.md`

---

## Dependencies & Execution Order

- **Phase 1 (US1)**: `T001`–`T004` touch separate files and can run in parallel.
- **Phase 2 (US2)**: `T005`–`T007` touch separate files and can run in parallel with Phase 1.
- **Phase 3 (Polish)**: `T008` can run in parallel; `T009` runs after `T001`–`T008`.

## Parallel Example

```text
T001 (static/finance-status.html) | T002 (static/finance-status.css) | T003 (static/finance-status.js) | T004 (tests/test_finance_status_ui.py) | T005 (app.py)
```

## Implementation Strategy

- **MVP First**: Complete `T001`–`T004` to add the confirmation popup for Add/Edit/Delete.
- **Incremental Delivery**: Complete `T005`–`T007` to remove the completed migration script, then `T008`–`T009` for documentation and validation.
