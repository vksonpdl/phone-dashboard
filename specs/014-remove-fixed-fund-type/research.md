# Research: Remove Fixed Fund-Type & Startup Migration

**Feature**: `014-remove-fixed-fund-type` | **Date**: 2026-12-17

## Decisions

### 1. Dedicated `migrations/` Subfolder Invoked from `app.py`
- **Decision**: Place the migration script at `migrations/migrate_fixed_to_emergency_fund.py` (with `migrations/__init__.py`) and invoke `run_migration()` during application startup in `app.py`.
- **Rationale**: Satisfies `FR-002` (dedicated subfolder, kicked in at startup) while reusing `modules.financial_status._open_connection()` and `_ensure_schema()` so DSN normalization and graceful error handling are never duplicated.

### 2. Collision-Safe Atomic Reassociation
- **Decision**: Within a single PostgreSQL transaction, if `Fixed` exists in `type_of_fund`: (1) ensure `Emergency Fund` exists, (2) merge/sum any `Fixed` rows that collide with an existing `Emergency Fund` row on `(year_month, asset_class_type_id)` and delete those collided `Fixed` rows, (3) update remaining `Fixed` rows to `Emergency Fund`, and (4) delete `Fixed` from `type_of_fund`.
- **Rationale**: Preserves `uq_financial_status_period_fund_asset` uniqueness and net worth totals (`FR-003`), and is 100% idempotent on repeat startups (`FR-004`).
