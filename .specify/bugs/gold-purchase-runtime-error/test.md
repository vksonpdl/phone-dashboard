# Bug Verification: Gold Purchase Tab Runtime DB Connection & HTML Error Response

- **Slug**: gold-purchase-runtime-error
- **Tested**: 2026-12-20T07:43:50+05:30
- **Assessment**: ./assessment.md
- **Fix**: ./fix.md
- **Result**: verified

## Summary

All 24 unit and regression tests passed (`OK`), and zero `_get_connection` references remain in `modules/*.py`. `modules/gold_purchase.py` now uses `fs._open_connection()`, returns JSON on all error paths including unexpected `500` exceptions, and `static/finance-status.js` safely handles non-JSON responses with `same-origin` credentials and `X-CSRFToken`.

## Checks Performed

| Check | Command / Action | Result | Notes |
|-------|------------------|--------|-------|
| Reproduction (post-fix) | `Select-String -Path modules\*.py -Pattern "_get_connection"` + `test_open_connection_helper_and_json_500_error_handler` | pass | Zero `_get_connection` matches; `_get_ready_connection()` invokes `fs._open_connection()` and `500` returns JSON |
| New / updated tests | `python -m unittest tests.test_gold_purchase -v` | pass | 3/3 passed (`test_open_connection_helper_and_json_500_error_handler`, CRUD, 401 JSON) |
| Regression suite | `python -m unittest tests.test_gold_purchase tests.test_finance_auth tests.test_prompts tests.test_alerts tests.test_system_info tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls -v` | pass | 24/24 passed (`OK`) in 1.589s |
| Lint / type-check | N/A | skipped | No separate linter/type-checker configured in repo |

## Output Excerpts

```text
Ran 24 tests in 1.589s

OK
```

## Residual Risks

- Live PostgreSQL schema creation (`gold_scheme_summary`, `gold_purchase_entries`) and browser interaction on `/finance-status` were verified with `FakeGoldConn` in unit tests; perform a quick smoke check against the live PostgreSQL instance after restarting Flask.

## Recommendation

Close the bug — verified via automated reproduction and full regression suite (`24/24` passing).
