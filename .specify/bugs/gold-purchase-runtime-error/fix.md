# Bug Fix: Gold Purchase Tab Runtime DB Connection & HTML Error Response

- **Slug**: gold-purchase-runtime-error
- **Fixed**: 2026-12-20T07:43:30+05:30
- **Assessment**: ./assessment.md
- **Status**: applied

## Summary

Fixed `modules/gold_purchase.py` to call `fs._open_connection()` (with `conn.close()` cleanup on schema errors), added JSON `HTTPException` and `Exception` (`500`) error handlers on `gold_purchase.bp`, and updated `static/finance-status.js` to send `credentials: "same-origin"` and parse responses safely via `parseJsonResponse()`.

## Changes

| File | Change | Notes |
|------|--------|-------|
| `modules/gold_purchase.py` | modified | Replaced `fs._get_connection()` with `fs._open_connection()`, added `try/except` cleanup in `_get_ready_connection()`, and added JSON `HTTPException` + `500` `Exception` error handlers |
| `static/finance-status.js` | modified | Added `credentials: "same-origin"` in `financeFetch()` and `parseJsonResponse(res)` across all Gold Purchase `fetch()` handlers |
| `tests/test_gold_purchase.py` | modified | Added `test_open_connection_helper_and_json_500_error_handler` and `commit()` on `FakeGoldConn` |

## Tests Added or Updated

- `tests/test_gold_purchase.py::TestGoldPurchaseApi::test_open_connection_helper_and_json_500_error_handler` — verifies `_get_ready_connection()` invokes `fs._open_connection()` and unhandled exceptions return HTTP `500` JSON instead of HTML.

## Local Verification

- Commands run: `C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_gold_purchase tests.test_finance_auth tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls -v` → **10/10 passed (`OK`)**.

## Deviations from Assessment

None.

## Follow-ups

- Run `/speckit-bug-test slug=gold-purchase-runtime-error` to record formal verification.
