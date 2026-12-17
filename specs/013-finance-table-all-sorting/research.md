# Research: Sort All Columns in Finance Tables

**Feature**: `013-finance-table-all-sorting` | **Date**: 2026-12-17

## Decisions

### 1. Unified Text & Numeric Comparator in `sortRows()`
- **Decision**: Extend `sortRows(rows, sortCfg)` in `static/finance-status.js` to detect string values and compare them case-insensitively via `localeCompare(..., { sensitivity: "base" })`, while keeping numeric comparison for numeric columns and placing `null` values last.
- **Rationale**: Reuses the existing single sort helper without duplicating logic.

### 2. Type-Aware Default Sort Direction on First Click
- **Decision**: Default first click on text columns (`fund`, `typeOfFund`, `assetClassType`) to `"asc"` (`A → Z`) and numeric columns (`current`, `previous`, `delta`) to `"desc"` (largest first), toggling on subsequent clicks.
- **Rationale**: Matches natural user expectations for alphabetical vs. financial ranking (`FR-003`).
