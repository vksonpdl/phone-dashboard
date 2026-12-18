# Quickstart: Alerts Management

## Prerequisites
- PostgreSQL connection configured (`DATABASE_URL` or `PGHOST`/`PGDATABASE`/`PGUSER`/`PGPASSWORD`).
- Optional auth env vars (`API_KEY`, `ALLOWED_USER_EMAIL`) configured when testing auth enforcement.

## Running & Verifying in Browser
1. Start the app: `python app.py`
2. Open `http://localhost:8080/` (**Patoli MotoHub-dashboard**).
3. Click the **Alerts** tab, toggle Dark/Light mode, sort columns, change page size, and test **Delete** / **Clear All** confirmation popups.

## Verifying with Unit Tests
```powershell
python -m unittest tests.test_alerts -v
```
