# Data Model: Finance Dashboard Charts Layout

## Client-Side Aggregation: Asset Class Type Allocation

- **Input**: `state.items` filtered to `item.yearMonth === state.selectedMonth`.
- **Grouping**: Aggregate `financialStatus` per `item.assetClassType` across all fund types in the selected period.
- **Filtering**:
  - Positive totals (`total > 0`) become donut slices with `share = (total / positiveGrandTotal) * 100`.
  - Non-positive totals (`total <= 0`) are excluded from donut slices and listed in `#chart-asset-allocation-note` (matching **Fund Type Allocation**).
- **Ordering**: Slices sorted descending by `total` for readability.
