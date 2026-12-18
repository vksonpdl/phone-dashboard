# Research: Updater Confirmation Popup & Migration Cleanup

## Decision 1: Custom In-Page Modal vs `window.confirm()`

- **Decision**: Implement a custom accessible in-page modal (`#updater-confirm-modal`) with `role="dialog"`, `aria-modal="true"`, explicit **Confirm** (`#updater-confirm-btn`) and **Cancel** (`#updater-cancel-btn`) buttons, and `Promise<boolean>`-based `requestConfirmation(...)` helper.
- **Rationale**: Browser `window.confirm()` blocks the thread, looks inconsistent across mobile/desktop browsers, and cannot be styled or tested reliably in HTML/DOM assertions. A single `requestConfirmation()` helper keeps all three actions (Add Record, Edit Save, Delete) DRY and non-duplicative.
- **Alternatives Considered**: `window.confirm()`. Rejected due to poor UX on mobile and lack of explicit Confirm/Cancel button controls.

## Decision 2: Removing Completed Migration Artifacts

- **Decision**: Remove `migrations/migrate_fixed_to_emergency_fund.py`, `migrations/__init__.py` (if no other migrations remain), the `run_migration()` import/call in `app.py`, `tests/test_migrations.py`, and references in `docs/features.md` and `docs/contributing.md`.
- **Rationale**: The `Fixed` → `Emergency Fund` migration has already completed in production, and keeping dead startup migration code and tests adds unnecessary maintenance surface.
- **Alternatives Considered**: Leaving `tests/test_migrations.py` or a no-op stub. Rejected because the user explicitly requested removing the migration script.
