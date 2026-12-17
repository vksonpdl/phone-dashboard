# Data Model: Finance Summary Layout, Totals & Sorting

**Feature**: `011-finance-summary-enhancements` | **Date**: 2026-12-17

## Client-Side State Extensions

- `state.sort`:
  - `fund`: `{ col: "current" | "previous" | "delta" | null, dir: "desc" | "asc" }`
  - `asset`: `{ col: "current" | "previous" | "delta" | null, dir: "desc" | "asc" }`
- `fundTotals`: `{ currentTotal: number, previousTotal: number | null, deltaTotal: number | null }` rendered in `#fund-summary-foot`.
