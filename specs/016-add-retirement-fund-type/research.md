# Research: Add Retirement Fund Type

## Decision 1: Seeding `Retirement Fund` in Existing & New Databases

- **Decision**: Append `"Retirement Fund"` to `TYPE_OF_FUND_SEEDS` in `modules/financial_status.py`.
- **Rationale**: `_ensure_schema(conn)` runs on the first Financial Status request per process and executes `INSERT INTO type_of_fund (name) VALUES (%s) ON CONFLICT (name) DO NOTHING` for every entry in `TYPE_OF_FUND_SEEDS`. This automatically and idempotently adds `Retirement Fund` to both new and existing PostgreSQL databases without requiring a separate migration script.
- **Alternatives Considered**: Creating a standalone startup migration under `migrations/` (like `014-remove-fixed-fund-type`). Rejected because `014` needed to reassociate existing `Fixed` records and delete a row, whereas adding a new seed value is additive and already handled by `_ensure_schema`.

## Decision 2: Frontend Color & Rollup Handling

- **Decision**: Add `"Retirement Fund": "#06b6d4"` to `FUND_COLORS` in `static/finance-status.js` (and optionally remove the deprecated `Fixed` entry or leave it harmlessly; replacing/keeping distinct colors).
- **Rationale**: All UI dropdowns (`#updater-add-fund`), tables (`Fund-Type Progress`, `Asset Class Breakdown`, `Records Table`), and rollups (`Net Worth`, `Gross Assets`) already derive fund types dynamically from `/api/v1/financial-status/lookups` and `/api/v1/financial-status`. Only `Debt` is treated as a liability in `renderSummary()`, so `Retirement Fund` is automatically included in Gross Assets and Net Worth. Adding an explicit color in `FUND_COLORS` guarantees a consistent, non-colliding color across both SVG charts (`Fund-Type Allocation` and `Fund-Type Progress Over Time`).
- **Alternatives Considered**: Relying on `FALLBACK_COLORS` index-based assignment. Rejected because index-based fallback colors can shift depending on which fund types appear in a given period.
