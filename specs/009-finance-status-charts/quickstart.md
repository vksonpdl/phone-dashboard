# Quickstart Validation Guide: Finance Status Charts

**Feature**: `009-finance-status-charts` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Route Test**:
   - Run `python -m unittest discover -s tests` (verifying `tests/test_finance_status_ui.py` confirms `/finance-status` includes the charts container and range dropdown).
2. **Browser Verification**:
   - Open `http://localhost:8080/finance-status` with multi-month data loaded.
   - Verify Chart 1 (round allocation) and Chart 2 (monthly trend) appear side by side after **Fund-Type Progress**.
   - Hover/click slices in Chart 1 and month columns/points in Chart 2 to verify exact value tooltips/readouts.
   - Switch Chart 2's dropdown from `Last 1 Year` (default) to `2 Years`, `5 Years`, `Complete`, etc., and verify missing months appear as line gaps labeled `"Missing"` on hover/select.
3. **Documentation Synchronization**:
   - Confirm `docs/features.md` documents the two charts, range selector, and interactive inspection.
