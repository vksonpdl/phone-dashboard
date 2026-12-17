# Data Model: Asset Class Total Row & 40:60 Chart Ratio

**Feature**: `012-finance-chart-ratio-totals` | **Date**: 2026-12-17

## Client-Side Entities

- `assetTotals`: `{ currentTotal: number, previousTotal: number | null, deltaTotal: number | null }` rendered in `#line-items-foot`.
