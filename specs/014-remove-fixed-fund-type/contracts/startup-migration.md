# Contract: Startup Migration & Updated Lookups

## Startup Migration (`migrations/migrate_fixed_to_emergency_fund.py`)
- `run_migration()` returns a status dict (`{"migrated": bool, "reassociated": int, "merged": int, "skipped": bool}`) and never raises `DatabaseUnavailableError` during `app.py` startup.

## Lookup Endpoint (`GET /api/v1/financial-status/lookups`)
- `typeOfFund`: `["Savings", "Emergency Fund", "Kuri", "Investment", "Debt"]` (5 items; `Fixed` removed).
- Submitting `typeOfFund: "Fixed"` to `POST` or `PUT` `/api/v1/financial-status` returns `400 Bad Request` (`Unknown typeOfFund: Fixed`).
