# Data Model: Add Retirement Fund Type

## Lookup Entity: `type_of_fund`

- **Table**: `type_of_fund (id BIGSERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL UNIQUE)`
- **Canonical Seed Values (`TYPE_OF_FUND_SEEDS`)**:
  1. `Savings`
  2. `Emergency Fund`
  3. `Kuri`
  4. `Investment`
  5. `Debt`
  6. `Retirement Fund` *(new)*

## Validation & Rollup Rules

- **Allowed Values**: Any `POST /api/v1/financial-status` or `PUT /api/v1/financial-status/<id>` request with `typeOfFund: "Retirement Fund"` resolves against `type_of_fund` and succeeds.
- **Uniqueness**: `(year_month, type_of_fund_id, asset_class_type_id)` remains unique in `financial_status`.
- **Asset/Liability Classification**: `Retirement Fund` is classified as an asset-side fund type (included in Gross Assets and Net Worth).
