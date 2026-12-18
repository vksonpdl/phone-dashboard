# Data Model: Fund-to-Asset Mapping & Config Tab

## 1. `asset_class_type` (Updated)
- `id`: `BIGSERIAL PRIMARY KEY`
- `name`: `VARCHAR(100) NOT NULL UNIQUE`
- `is_active`: `BOOLEAN NOT NULL DEFAULT TRUE`

## 2. `fund_asset_mapping` (New)
- `id`: `BIGSERIAL PRIMARY KEY`
- `type_of_fund_id`: `BIGINT NOT NULL REFERENCES type_of_fund(id)`
- `asset_class_type_id`: `BIGINT NOT NULL REFERENCES asset_class_type(id)`
- **Constraint**: `UNIQUE (type_of_fund_id, asset_class_type_id)`

## 3. Seeded Allowed Mappings (`FUND_ASSET_MAPPING_SEEDS`, 16 pairs)
1. `Savings` : `Kunhimangalam Service Bank`
2. `Savings` : `Madai Service Bank`
3. `Savings` : `HDFC`
4. `Savings` : `SBI`
5. `Emergency Fund` : `Mutual Fund`
6. `Emergency Fund` : `Kunhimangalam Service Bank`
7. `Emergency Fund` : `HDFC`
8. `Kuri` : `Kuri`
9. `Investment` : `Mutual Fund`
10. `Investment` : `Stock`
11. `Investment` : `SVG`
12. `Investment` : `Physical Gold`
13. `Retirement Fund` : `Mutual Fund`
14. `Retirement Fund` : `NPS`
15. `Retirement Fund` : `Provident Fund`
16. `Debt` : `Credit Card`
