# Quickstart Validation Guide: Finance Status SPA UI

**Feature**: `008-finance-status-ui` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Route Test**:
   - Run `python -m unittest discover -s tests` (verifying `tests/test_finance_status_ui.py` confirms `GET /finance-status` returns `200 OK`).
2. **Browser Verification (`/finance-status`)**:
   - Start `app.py` with PostgreSQL configured (`TELGRAM_BOT_ENABLE=false` on laptop).
   - Open `http://localhost:8080/finance-status`.
   - **Tab 1 (Index / Summary)**: Verify Net Total, Fund-Type Subtotals, Month-over-Month Progress, and Line-Item Breakdown render and update when switching `Year & Month`.
   - **Tab 2 (Add Finance Summary)**: Switch tabs without page reload, verify `Type of Fund` and `Asset Class/Type` dropdowns load from `/api/v1/financial-status/lookups`, add 1+ rows, submit, verify status banner shows API result, and switch back to **Index / Summary** to confirm updated data.
3. **Documentation Synchronization**:
   - Confirm `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md` document `/finance-status`.
