# Bug Assessment: Gold Purchase Tab Runtime DB Connection & HTML Error Response

- **Slug**: gold-purchase-runtime-error
- **Created**: 2026-12-20T07:42:00+05:30
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: high

## Report (verbatim or summarized)

Runtime errors on the Gold Purchase tab of the Finance Status Tracker:
1. Backend log error: `AttributeError: module 'modules.financial_status' has no attribute '_get_connection'. Did you mean '._open_connection'?`
2. Frontend error: `"Network error: Unexpected token '<', "<!doctype "... is not valid JSON"` when loading or interacting with the Gold Purchase tab.

## Symptom

Opening or interacting with the **Gold Purchase** tab fails with a `500 Internal Server Error` HTML page on the backend (`AttributeError` in `modules/gold_purchase.py`), which causes the frontend's `res.json()` call to throw `"Unexpected token '<', "<!doctype "... is not valid JSON"`.

## Reproduction

1. Sign in at `/login` and open `/finance-status`.
2. Click the **Gold Purchase** tab (triggering `GET /api/v1/gold-purchase/scheme` and `GET /api/v1/gold-purchase/entries`).
3. Observe `AttributeError: module 'modules.financial_status' has no attribute '_get_connection'` in Flask logs and `"Network error: Unexpected token '<', "<!doctype "... is not valid JSON"` in the UI banner.

## Suspected Code Paths

- `modules/gold_purchase.py:66-69` — `_get_ready_connection()` calls `fs._get_connection()` instead of `fs._open_connection()` (unlike `modules/prompts.py:43`), and lacks connection cleanup if `_ensure_schema(conn)` raises.
- `modules/gold_purchase.py:72-78` — Registers `@bp.errorhandler` only for `ValidationError` and `DatabaseUnavailableError`, so unexpected exceptions return Flask's default HTML `500` page instead of JSON.
- `static/finance-status.js:7-25` — `financeFetch()` does not explicitly set `credentials: "same-origin"`, and Gold Purchase handlers call `res.json()` directly without checking `Content-Type` / handling non-JSON responses gracefully.

## Root Cause Hypothesis

Confidence: **high**. `modules/gold_purchase.py:67` referenced a non-existent helper `fs._get_connection()` instead of `fs._open_connection()` defined in `modules/financial_status.py:114`. That raised an unhandled `AttributeError` on every `/api/v1/gold-purchase/*` request, causing Flask to return its default `500` HTML error page (`<!doctype html>...`), which in turn caused `res.json()` in `static/finance-status.js` to fail with `Unexpected token '<'`.

## Proposed Remediation

**Preferred**:
1. In `modules/gold_purchase.py`, update `_get_ready_connection()` to call `fs._open_connection()` with a `try/except` that closes `conn` if `_ensure_schema(conn)` fails, and add `@bp.errorhandler(Exception)` (logging the exception and returning JSON `{"error": "Internal server error"}` with HTTP `500`) and `@bp.errorhandler(HTTPException)` (returning JSON `{"error": err.description}` with `err.code`) so Gold Purchase endpoints never emit HTML error pages.
2. In `static/finance-status.js`, set `credentials: "same-origin"` in `financeFetch()`, add a `parseJsonResponse(res)` helper used by Gold Purchase callers so non-JSON responses surface a clean error message instead of throwing `SyntaxError: Unexpected token '<'`, and confirm all Gold Purchase `fetch()` calls target `/api/v1/gold-purchase/*`.
3. Add tests in `tests/test_gold_purchase.py` exercising the real `_get_ready_connection()` -> `fs._open_connection()` path and verifying unexpected exceptions return HTTP `500` JSON (not HTML).

**Files likely to change**:
- `modules/gold_purchase.py`
- `static/finance-status.js`
- `tests/test_gold_purchase.py`

**Tests to add or update**:
- Verify `_get_ready_connection()` calls `fs._open_connection()` and cleans up `conn` on schema error.
- Verify unhandled exceptions in `gold_purchase` return HTTP `500` JSON (`{"error": ...}`) instead of HTML.

## Risks & Considerations

- Ensuring `tests/test_gold_purchase.py` tests the real `_get_ready_connection()` path (not only mocking `_get_ready_connection` away) prevents `AttributeError` regressions on helper renames.

## Open Questions

None.
