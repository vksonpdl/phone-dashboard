# Research: Fund-to-Asset Mapping & Config Tab

## Decision 1: Schema Evolution for Existing & New Databases

- **Decision**: Extend `_ensure_schema(conn)` in `modules/financial_status.py` to run `ALTER TABLE asset_class_type ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE`, `CREATE TABLE IF NOT EXISTS fund_asset_mapping (...)`, and idempotently seed all 16 `FUND_ASSET_MAPPING_SEEDS` via `ON CONFLICT DO NOTHING`.
- **Rationale**: Keeps database initialization self-contained and idempotent on first Financial Status request for both fresh and existing PostgreSQL databases.
- **Alternatives Considered**: Separate startup migration script. Rejected because `_ensure_schema` already manages `type_of_fund` and `asset_class_type` table creation and seeding lazily.

## Decision 2: One-to-Many Config Mapping & Soft Delete Model

- **Decision**: Store `is_active` on `asset_class_type` (per requirement 6.3) and store `(type_of_fund_id, asset_class_type_id)` pairs in `fund_asset_mapping`. Expose `GET /api/v1/financial-status/mappings` (defaulting to active-only, with `?includeInactive=true` for **Config Mapping**), `POST /api/v1/financial-status/mappings` (`{assetClassType, typeOfFunds}`), and `PATCH /api/v1/financial-status/asset-classes/<id>/status` (`{isActive: true|false}`).
- **Rationale**: Grouping mappings by `asset_class_type` in **Config Mapping** makes one-to-many relationships and per-asset-class Soft Delete / Re-activate intuitive and unambiguous while keeping `GET /mappings` simple for **Finance Summary Updater**.
- **Alternatives Considered**: Separate `DELETE`/`POST` endpoints per mapping row. Rejected because soft delete is defined on `asset_class_type.is_active`.
