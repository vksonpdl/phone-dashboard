# Data Model: Finance Status Charts

**Feature**: `009-finance-status-charts` | **Date**: 2026-12-17

## Client-Side Chart Models

### 1. `AllocationSlice` (Chart 1)
- `label`: `typeOfFund` name
- `value`: Sum of `financialStatus` in `selectedMonth` (positive values only, `> 0`)
- `percentage`: `(value / totalPositive) * 100`
- `color`: Deterministic palette color per `typeOfFund`

### 2. `FundTypeSeries` (Chart 2)
- `rangeKey`: `"1y"` (default) | `"2y"` | `"3y"` | `"5y"` | `"10y"` | `"all"`
- `months`: Continuous chronological `YYYY-MM[]` array for the selected `rangeKey`
- `series[]`: Array of `{ label, color, values: (number | null)[] }` where `null` represents a missing month
