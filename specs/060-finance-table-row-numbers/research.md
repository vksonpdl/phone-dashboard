# Research: Sequential Row Numbering & Detailed Plan Header Rename

- **Decision**: Use `<th>#</th>` (non-sortable index column, matching Gold Purchase Details `#`) as the first column in both `#bp-detail-table` and `#vehicle-loan-payments-table`, and render `tdIdx.textContent = String(idx + 1)` inside `sorted.forEach((item, idx) => ...)` in both `renderBudgetDetails()` and `renderVehicleLoanPayments()`.
- **Rationale**: Numbering during post-sort rendering guarantees `1, 2, 3, ...` always reflects the visible row order after any sort, add, edit, insert, delete, or clone.
