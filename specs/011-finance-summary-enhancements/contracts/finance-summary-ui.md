# UI Contract: Finance Summary Enhancements

1. **Section Order in `#tab-summary`**:
   - Toolbar (`Period` + `Refresh`) → Summary Cards → `.charts-row` (Chart 1 & Chart 2) → **Fund-Type Progress** (with `<tfoot>` Total row) → **Asset Class Breakdown**.
2. **Chart 2 Period Binding**:
   - `buildMonthAxis(rangeKey, items, state.selectedMonth)` ends at `state.selectedMonth`; series exclude records with `yearMonth > state.selectedMonth`.
3. **Sortable Headers**:
   - `Current Status` (`data-sort="current"`), `Previous Month` (`data-sort="previous"`), `Monthly Progress (Δ)` (`data-sort="delta"`) in both tables toggle `desc` ↔ `asc` on click and show `▼` / `▲`.
