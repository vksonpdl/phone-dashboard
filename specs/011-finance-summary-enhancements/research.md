# Research: Finance Summary Layout, Totals & Sorting

**Feature**: `011-finance-summary-enhancements` | **Date**: 2026-12-17

## Decisions

### 1. Period-Bounded Chart 2 (`endMonth = state.selectedMonth`)
- **Decision**: Pass `state.selectedMonth` as the upper-bound `endMonth` into `buildMonthAxis(rangeKey, items, endMonth)` and filter `items` to `yearMonth <= endMonth` when building Chart 2's series.
- **Rationale**: Directly satisfies `FR-002` — selecting any historical month in the **Period** dropdown scopes Chart 2 up to that month instead of always showing future months beyond the selected period.

### 2. Pinned Total Row via `<tfoot>`
- **Decision**: Place the **Total** row in `<tfoot id="fund-summary-foot">` inside the **Fund-Type Progress** table rather than inside `<tbody>`.
- **Rationale**: Keeps the Total row structurally separated from sortable `<tbody>` rows and pinned at the bottom (`FR-005`).

### 3. Client-Side Numeric Column Sorting
- **Decision**: Store per-table sort state (`state.sort.fund`, `state.sort.asset`) and sort the computed row arrays in JavaScript before rendering `<tbody>`. Null/missing values (`prevMonth === null`) are placed after numeric values in both directions.
- **Rationale**: Instant (<1ms) sorting with zero backend calls, preserves sort state across Period changes, and works uniformly for both tables.
