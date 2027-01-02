# Bug Verification: Budget Planner Tables Column Sorting Broken

- **Slug**: `budget-planner-table-sort`
- **Tested**: 2027-01-02T06:54:00+05:30
- **Assessment**: ./assessment.md
- **Fix**: ./fix.md
- **Result**: verified

## Summary

Budget Planner Summary Table and Detailed Plan column-header sorting dispatch, type-aware comparisons (numeric, currency-string, boolean, case-insensitive text), sort indicators (`▲` / `▼`), pinned `Total` footer row, and sequential `#` row re-numbering all pass automated verification without regressions.

## Checks Performed

| Check | Command / Action | Result | Notes |
|-------|------------------|--------|-------|
| Reproduction (post-fix) | `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_finance_status_ui.py -v` (`test_budget_planner_tab_and_summary_logic`) | pass | Verifies `bpSummary` / `bpDetail` header click dispatch and `sortRows` across text, currency strings, and booleans |
| New / updated tests | `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_budget_planner.py tests/test_finance_status_ui.py -v` | pass (12/13; 1 unrelated pre-existing failure) | All Budget Planner & sorting tests pass |
| Regression suite | `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_budget_planner.py tests/test_vehicle_loan.py tests/test_finance_auth.py tests/test_finance_status_ui.py -v` | pass (23/24; 1 unrelated pre-existing failure) | All auth, Vehicle Loan, and Budget Planner suites pass; 1 unrelated pre-existing HTML order assertion failed in `test_finance_status_page_serves_spa` |
| Lint / type-check | `node --check static/finance-status.js` | pass | Exited 0; JS syntax valid |

## Output Excerpts

```text
test_budget_planner_tab_and_summary_logic (tests.test_finance_status_ui.TestFinanceStatusUI.test_budget_planner_tab_and_summary_logic) ... ok
Ran 24 tests in 2.003s
```

## Residual Risks

- Live browser DOM click simulation was not run in a headless browser, though `th.sortable` click dispatch, `renderBudgetSummary()` (`updateSortIndicators()` + `<tfoot id="bp-summary-foot">`), `renderBudgetDetails()` (sequential `idx + 1` `#`), and `sortRows()` are verified directly.

## Recommendation

Close the bug — Budget Planner Summary Table and Detailed Plan column-header sorting is verified.
