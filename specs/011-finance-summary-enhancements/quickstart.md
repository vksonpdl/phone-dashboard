# Quickstart Validation Guide: Finance Summary Enhancements

**Feature**: `011-finance-summary-enhancements` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Route Test**: `python -m unittest discover -s tests` (verifying `tests/test_finance_status_ui.py` confirms `fund-summary-foot` and sortable headers are served).
2. **Browser Verification (`/finance-status`)**:
   - Confirm `.charts-row` appears above **Fund-Type Progress**.
   - Confirm **Fund-Type Progress** shows a **Total** row at the bottom matching the sum of all fund-type rows.
   - Change **Period** dropdown to an earlier month and verify Chart 2 ends at that month.
   - Click `Current Status`, `Previous Month`, and `Monthly Progress (Δ)` headers in both tables to verify desc/asc sorting while **Total** stays at the bottom.
3. **Documentation Synchronization**: Confirm `docs/features.md` reflects the updated layout, Total row, period-bounded Chart 2, and sorting.
