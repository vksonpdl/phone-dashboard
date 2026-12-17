# Data Model: Remove Fixed Fund-Type & Startup Migration

**Feature**: `014-remove-fixed-fund-type` | **Date**: 2026-12-17

## Updated Lookup Seed (`type_of_fund`)

- **Active Values (5)**: `Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`
- **Removed Value**: `Fixed`

## Migration State Transitions

1. `Fixed` present in `type_of_fund` → reassociate/merge `financial_status` rows to `Emergency Fund` → delete `Fixed` from `type_of_fund`.
2. `Fixed` absent in `type_of_fund` → idempotent no-op.
3. Database unconfigured/unreachable → graceful skip without failing `app.py` startup.
