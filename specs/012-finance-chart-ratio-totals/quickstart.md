# Quickstart Validation Guide: Asset Class Total Row & 40:60 Chart Ratio

**Feature**: `012-finance-chart-ratio-totals` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Route Test**: `python -m unittest discover -s tests` (verifying `tests/test_finance_status_ui.py` confirms `line-items-foot` is present).
2. **Browser Verification (`/finance-status`)**:
   - Confirm Chart 1 takes 40% and Chart 2 takes 60% of `.charts-row` on desktop/tablet, and stacks on `<= 768px`.
   - Confirm **Asset Class Breakdown** displays a **Total** row at the bottom matching the sum of all line items and stays pinned when sorted.
3. **Documentation Synchronization**: Confirm `docs/features.md` notes the **Asset Class Breakdown** Total row and 40:60 chart layout.
