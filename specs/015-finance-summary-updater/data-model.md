# Data Model: Finance Summary Updater Tab

**Feature**: `015-finance-summary-updater` | **Date**: 2026-12-17

## Client-Side State

- `updaterPeriod`: `YYYY-MM` string (defaults to `currentYearMonth()`).
- `updaterPeriods`: Deduplicated descending `YYYY-MM[]` (`[currentYearMonth(), ...recordedMonths]`).
- `updaterRecords`: Array of `{ id, yearMonth, typeOfFund, assetClassType, financialStatus, createdDateTime, lastUpdatedTime }` for `updaterPeriod`.
- `editingRecordId`: `number | null` tracking which row is currently in inline edit mode.
