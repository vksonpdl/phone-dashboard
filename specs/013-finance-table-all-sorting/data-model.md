# Data Model: Sort All Columns in Finance Tables

**Feature**: `013-finance-table-all-sorting` | **Date**: 2026-12-17

## Client-Side Sort Keys

- **Fund-Type Progress (`fund`)**: `fund` (string), `current` (number), `previous` (number | null), `delta` (number | null)
- **Asset Class Breakdown (`asset`)**: `typeOfFund` (string), `assetClassType` (string), `current` (number), `previous` (number | null), `delta` (number | null)
