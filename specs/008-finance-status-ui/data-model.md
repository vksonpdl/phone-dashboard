# Data Model: Finance Status SPA UI

**Feature**: `008-finance-status-ui` | **Date**: 2026-12-17

## Client-Side View Models

### 1. `FinanceSummaryView` (Index / Summary Tab)
- **Inputs**: `items[]` from `GET /api/v1/financial-status`
- **Derived Fields**:
  - `availableMonths`: Sorted descending list of distinct `yearMonth` values
  - `selectedMonth`: Currently selected `YYYY-MM` (defaults to latest month)
  - `previousMonth`: Immediately preceding `YYYY-MM` in `availableMonths` (or `null` if none)
  - `netTotal`: Sum of `financialStatus` in `selectedMonth`
  - `netDelta`: `netTotal - prevNetTotal` (or `null` when `previousMonth` is `null`)
  - `fundSummaries[]`: Grouped by `typeOfFund` with `currentTotal`, `previousTotal`, and `delta`
  - `lineItems[]`: Rows for `selectedMonth` with `typeOfFund`, `assetClassType`, `currentStatus`, `previousStatus`, `delta`

### 2. `BatchEntryDraft` (Add Finance Summary Tab)
- **Lookup Options**: `typeOfFund[]` and `assetClassType[]` from `GET /api/v1/financial-status/lookups`
- **Rows**: Array of `{ yearMonth, typeOfFund, assetClassType, financialStatus }`
- **Submission Status**: `{ ok, httpStatus, message }` displayed after `POST /api/v1/financial-status`
