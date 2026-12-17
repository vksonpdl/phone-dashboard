# Quickstart Validation Guide: Finance Summary Updater Tab

**Feature**: `015-finance-summary-updater` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Route Test**: `python -m unittest discover -s tests` (verifying `tests/test_finance_status_ui.py` confirms `"Finance Summary Updater"`, `updater-period-select`, `updater-records-body`, and `updater-add-form` are present).
2. **Browser Verification (`/finance-status`)**:
   - Switch to **Finance Summary Updater** and verify Period dropdown defaults to current `YYYY-MM` and lists all distinct months descending.
   - Switch Period and confirm table reloads automatically (or shows empty state).
   - Add a new record (and attempt a duplicate to verify `409` error banner).
   - Edit an existing record's `Current Status` (including negative values) and Delete a record, verifying both the updater table and **Index / Summary** refresh.
3. **Documentation Synchronization**: Confirm `README.md` and `docs/features.md` reflect **Finance Summary Updater**.
