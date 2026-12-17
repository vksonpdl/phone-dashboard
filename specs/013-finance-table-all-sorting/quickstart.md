# Quickstart Validation Guide: Sort All Columns in Finance Tables

**Feature**: `013-finance-table-all-sorting` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Route Test**: `python -m unittest discover -s tests` (verifying `tests/test_finance_status_ui.py` confirms `data-sort="fund"`, `data-sort="typeOfFund"`, `data-sort="assetClassType"` are present).
2. **Browser Verification (`/finance-status`)**:
   - Click `Type of Fund` and `Asset Class / Type` headers to verify `A → Z` (`▲`) and `Z → A` (`▼`) sorting, plus numeric columns (`▼`/`▲`) with pinned **Total** rows.
3. **Documentation Synchronization**: Confirm `docs/features.md` notes sorting on all columns in both tables.
