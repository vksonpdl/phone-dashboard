# Bug Fix: Budget Planner Tables Column Sorting Broken

- **Slug**: `budget-planner-table-sort`
- **Fixed**: 2027-01-02T06:53:00+05:30
- **Assessment**: ./assessment.md
- **Status**: applied

## Summary

Fixed `th.sortable` click dispatch in `static/finance-status.js` so `bpSummary` and `bpDetail` column clicks re-render `renderBudgetSummary()` and `renderBudgetDetails()` with `asc` defaults for `category`, `paymentType`, and `spendType`, added `updateSortIndicators()` to `renderBudgetSummary()`, and upgraded `sortRows()` to handle `null`/`undefined`, booleans, and currency-formatted strings numerically.

## Changes

| File | Change | Notes |
|------|--------|-------|
| `static/finance-status.js` | modified | Updated `sortRows()`, `th.sortable` click handler, and `renderBudgetSummary()` |
| `tests/test_finance_status_ui.py` | added test | Extended `test_budget_planner_tab_and_summary_logic` with `bpSummary`/`bpDetail` dispatch and `sortRows` tests |

## Diff Highlights (optional)

```javascript
} else if (tbl === "bpSummary") {
  renderBudgetSummary();
} else if (tbl === "bpDetail") {
  renderBudgetDetails();
} else {
  renderSummary();
}
```

## Tests Added or Updated

- `tests/test_finance_status_ui.py::TestFinanceStatusUI::test_budget_planner_tab_and_summary_logic` — Verifies `th.sortable` dispatch for `bpSummary` and `bpDetail` and runs `sortRows` under Node for case-insensitive text, currency-string numeric sorting (`"₹500.00" < "₹2,000.00" < "₹10,000.00"`), and boolean (`isDefault`) sorting.

## Local Verification

- Commands run: `node --check static/finance-status.js` → exited 0 (syntax valid)
- Commands run: `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_budget_planner.py tests/test_finance_status_ui.py -v` → 12/13 passed (all Budget Planner & sorting tests passed; 1 unrelated pre-existing failure in `test_finance_status_page_serves_spa`)

## Deviations from Assessment

None.

## Follow-ups

- Run `/speckit-bug-test slug=budget-planner-table-sort` to verify end-to-end and record `test.md`.
