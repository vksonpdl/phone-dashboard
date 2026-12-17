# Data Model: Monthly Financial Status Tracker API

**Feature**: `006-monthly-financial-status` | **Date**: 2026-12-17

## PostgreSQL Tables

### 1. `type_of_fund` (Seeded Lookup Table)
| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | `BIGSERIAL` | `PRIMARY KEY` | Unique identifier |
| `name` | `VARCHAR(100)` | `NOT NULL`, `UNIQUE` | Fund type display name |

**Seed Values (6)**: `Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, `Fixed`.

### 2. `asset_class_type` (Seeded Lookup Table)
| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | `BIGSERIAL` | `PRIMARY KEY` | Unique identifier |
| `name` | `VARCHAR(100)` | `NOT NULL`, `UNIQUE` | Asset class display name |

**Seed Values (12)**: `Kunhimangalam Service Bank`, `Madai Service Bank`, `HDFC`, `SBI`, `Mutual Fund`, `Kuri`, `Stock`, `SVG`, `Physical Gold`, `NPS`, `Provident Fund`, `Credit Card`.

### 3. `financial_status` (Snapshots Table)
| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | `BIGSERIAL` | `PRIMARY KEY` | Auto-generated unique identifier |
| `year_month` | `VARCHAR(7)` | `NOT NULL` | Reporting period in `YYYY-MM` format (e.g., `2026-12`) |
| `type_of_fund_id` | `BIGINT` | `NOT NULL`, `REFERENCES type_of_fund(id)` | Foreign key to `type_of_fund` |
| `asset_class_type_id` | `BIGINT` | `NOT NULL`, `REFERENCES asset_class_type(id)` | Foreign key to `asset_class_type` |
| `current_status` | `BIGINT` | `NOT NULL` | Signed 64-bit integer monetary balance (supports negative values) |
| `created_date_time` | `TIMESTAMP` | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | Initial creation timestamp (immutable on update) |
| `last_updated_time` | `TIMESTAMP` | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | Last modification timestamp (refreshed on update) |

**Unique Constraint**: `uq_financial_status_period_fund_asset` on `(year_month, type_of_fund_id, asset_class_type_id)`.

## Validation Rules

- `yearMonth`: Required string matching `^\d{4}-(0[1-9]|1[0-2])$`.
- `typeOfFund`: Required string matching an existing `type_of_fund.name`.
- `assetClassType`: Required string matching an existing `asset_class_type.name`.
- `financialStatus`: Required integer (reject `bool`, `float`, `str`, `None`) within signed 64-bit integer bounds (`-9223372036854775808` to `9223372036854775807`).
- Batch `POST`: Request body must be a non-empty JSON list (`len >= 1`) with no duplicate `(yearMonth, typeOfFund, assetClassType)` tuples within the batch or against existing rows.
