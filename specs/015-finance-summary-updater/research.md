# Research: Finance Summary Updater Tab

**Feature**: `015-finance-summary-updater` | **Date**: 2026-12-17

## Decisions

### 1. Period-Scoped Updater Fetching Live API Data
- **Decision**: On tab activation and on `#updater-period-select` change, fetch `GET /api/v1/financial-status?yearMonth=<selected>` so the **Records Table** always reflects live database state for the selected period, while populating the Period dropdown from `currentYearMonth()` unioned with all distinct `yearMonth` values from `GET /api/v1/financial-status`, sorted descending.
- **Rationale**: Directly satisfies `FR-002` and `FR-003` with minimal overhead using existing backend endpoints.

### 2. Inline Row Edit & Direct Delete
- **Decision**: Implement inline row editing (`Edit` → `<input type="number">` + `Save`/`Cancel` invoking `PUT /api/v1/financial-status/<id>`) and `Delete` invoking `DELETE /api/v1/financial-status/<id>`, then refreshing both the updater table and `Index / Summary`.
- **Rationale**: Keeps the SPA fast and self-contained without modal dialogs, supporting positive, zero, and negative `financialStatus` updates (`FR-005`, `FR-006`).
