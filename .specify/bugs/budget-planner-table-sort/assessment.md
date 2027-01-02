# Bug Assessment: Budget Planner Tables Column Sorting Broken

- **Slug**: `budget-planner-table-sort`
- **Created**: 2027-01-02T06:51:00+05:30
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: medium

## Report (verbatim or summarized)

Fix the column-sorting functionality on both tables inside the Budget Planner tab of the Finance Status Tracker dashboard:
- **Summary Table**: Sortable by `Type of Payment`, `Total`, `Paid`, and `Pending` while keeping the `Total` summary footer row pinned at the bottom.
- **Detailed Plan Table**: Sortable by `Category`, `Default`, `Total`, `Paid`, `Pending`, `Type of Payment`, and `Type of Spend`, while keeping the sequential row-number column (`#`) dynamically re-numbered (`1, 2, 3, ...`) after every sort operation.
- Numeric currency columns (`Total`, `Paid`, `Pending`) must sort numerically (stripping currency symbols and commas if strings), text columns (`Category`, `Type of Payment`, `Type of Spend`) must sort case-insensitively alphabetically, boolean/checkbox columns (`Default`) must sort cleanly by checked state (`true` vs `false`), and active sort-direction indicators (`▲` / `▼`) must update cleanly.

## Symptom

Clicking any sortable column header (`th.sortable`) in either the Budget Planner **Summary Table** (`data-table="bpSummary"`) or **Detailed Plan** table (`data-table="bpDetail"`) updates `state.sort[tbl]` but does **not** re-render the Budget Planner tables or update their sort-direction indicators (`▲` / `▼`). Instead, the click handler falls through to `else { renderSummary(); }`, which re-renders Tab 1 (`Summary`) instead of Budget Planner.

Expected behavior: Clicking any sortable header in `#bp-summary-table` or `#bp-detail-table` toggles `asc`/`desc`, re-renders that table with type-aware comparisons (numeric, boolean, case-insensitive text), keeps `<tfoot id="bp-summary-foot">` pinned at the bottom of Summary Table, re-numbers `#` (`1, 2, 3, ...`) in Detailed Plan, and updates `▲`/`▼` indicators.

## Reproduction

1. Open `/finance-status`, log in, and switch to the **Budget Planner** tab.
2. Ensure at least two items exist across different categories, `Default` states, `Total`/`Paid`/`Pending` amounts, and `Type of Payment` values.
3. Click any sortable column header in **Summary Table** (`Type of Payment`, `Total`, `Paid`, `Pending`) or **Detailed Plan** (`Category`, `Default`, `Total`, `Paid`, `Pending`, `Type of Payment`, `Type of Spend`).
4. Observe that the Budget Planner table rows do not reorder and the `▲` / `▼` indicator on the clicked header does not update.

## Suspected Code Paths

- `static/finance-status.js:854-891` — `document.querySelectorAll("th.sortable").forEach(...)` click handler lacks `else if (tbl === "bpSummary")` (`renderBudgetSummary(); updateSortIndicators();`) and `else if (tbl === "bpDetail")` (`renderBudgetDetails();`), falling through to `renderSummary()`. Also `isTextOrDateAscDefault` omits `"category"`, `"paymentType"`, `"spendType"`.
- `static/finance-status.js:669-684` — `sortRows(rows, sortCfg)`:
  - Only checks `=== null` (not `== null` / `undefined`).
  - Does not explicitly normalize boolean values (`Number(av) - Number(bv)`) or strip currency symbols/commas (`₹`, `,`) if string-formatted numbers are passed.
- `static/finance-status.js:3270-3325` — `renderBudgetSummary()` does not call `updateSortIndicators()` when invoked independently.
- `static/finance-status.html:546-573` — `#bp-summary-table` (`data-table="bpSummary"`, `<tfoot id="bp-summary-foot">`) and `#bp-detail-table` (`data-table="bpDetail"`).

## Root Cause Hypothesis

Confidence: **high**.

When the Budget Planner tab was added with `state.sort.bpSummary` and `state.sort.bpDetail`, the shared `th.sortable` click listener at `static/finance-status.js:881-890` was not updated with branches for `tbl === "bpSummary"` and `tbl === "bpDetail"`, so every Budget Planner header click fell through to `renderSummary()` (Tab 1) instead of `renderBudgetSummary()` / `renderBudgetDetails()`. Additionally, `renderBudgetSummary()` omitted `updateSortIndicators()`, `isTextOrDateAscDefault` omitted `"category"`, `"paymentType"`, and `"spendType"`, and `sortRows()` lacked `undefined` guards and explicit boolean/currency-string handling.

## Proposed Remediation

**Preferred**: Update `static/finance-status.js`:
1. In the `th.sortable` click handler (`static/finance-status.js:854-891`):
   - Add `"category"`, `"paymentType"`, and `"spendType"` to `isTextOrDateAscDefault`.
   - Add `else if (tbl === "bpSummary") { renderBudgetSummary(); updateSortIndicators(); }` and `else if (tbl === "bpDetail") { renderBudgetDetails(); }` before the final `else { renderSummary(); }`.
2. In `renderBudgetSummary()` (`static/finance-status.js:3270-3325`), call `updateSortIndicators()` at the end so Summary Table header indicators stay synchronized.
3. In `sortRows(rows, sortCfg)` (`static/finance-status.js:669-684`):
   - Guard `av == null` and `bv == null` (handling both `null` and `undefined`).
   - Handle `typeof av === "boolean" && typeof bv === "boolean"` via `Number(av) - Number(bv)`.
   - When both `av` and `bv` are numeric or currency-formatted strings (parsed via `parseNumericValue` when not empty), compare numerically; otherwise compare strings case-insensitively with `localeCompare(..., { sensitivity: "base" })`.

**Files likely to change**:
- `static/finance-status.js`
- `tests/test_finance_status_ui.py` (add Node-backed JS unit tests verifying `sortRows` across numeric, currency-string, boolean, and case-insensitive text columns, plus `th.sortable` dispatch for `bpSummary` and `bpDetail`)

**Tests to add or update**:
- Verify `sortRows` sorts numbers and `"₹1,200.50"` strings numerically, booleans (`true`/`false`) by checked state, and text case-insensitively.
- Verify `th.sortable` click handler in `static/finance-status.js` dispatches `bpSummary` to `renderBudgetSummary` and `bpDetail` to `renderBudgetDetails`.

## Risks & Considerations

- Modifying `sortRows()` affects all tables (`fund`, `asset`, `gold`, `updater`, `loanPayments`, `bpSummary`, `bpDetail`), so keeping ISO dates (`"2026-12-10"`) as string comparisons (ensuring `parseNumericValue` does NOT treat `"2026-12-10"` as a number — `Number("2026-12-10")` is already `NaN`) avoids breaking date sorting.

## Open Questions

- None.
