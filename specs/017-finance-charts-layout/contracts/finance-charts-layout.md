# Interface Contracts: Finance Dashboard Charts Layout

## Finance Status Tracker UI (`/finance-status` → **Index / Summary**)

1. **Row 1 (`.charts-row`, 50:50 on desktop/tablet, 1-column on `<= 768px`)**:
   - **Left Card**: `Fund Type Allocation` (`#chart-allocation-readout`, `#chart-allocation`, `#chart-allocation-note`)
   - **Right Card**: `Asset Class Type Allocation` (`#chart-asset-allocation-readout`, `#chart-asset-allocation`, `#chart-asset-allocation-note`)
2. **Row 2 (`.chart-full-row`, 100% width directly below `.charts-row`, above `Fund-Type Progress`)**:
   - **Full-Width Card**: `Fund-Type Progress Over Time` (`#chart-range-select`, `#chart-trend-readout`, `#chart-trend`)
3. **Interactive Behavior**:
   - Hovering or clicking a slice or legend item in **Asset Class Type Allocation** updates `#chart-asset-allocation-readout` with `<Asset Class>: <formatted amount> (<pct>%)`.
   - Changing the Period or Time Range dropdown refreshes all affected charts consistently.
