# Quickstart Validation: Add Retirement Fund Type

## 1. Automated Unit Tests

Run from repository root:
```powershell
python -m unittest discover -s tests
```
Expected: All tests pass, including `Retirement Fund` lookup seeding and `POST`/`PUT` acceptance in `tests/test_financial_status.py`.

## 2. End-to-End UI & API Verification

1. Start the application (`python app.py` or with `$env:TELGRAM_BOT_ENABLE="false"`).
2. Verify `GET http://localhost:8080/api/v1/financial-status/lookups` includes `"Retirement Fund"` in `typeOfFund`.
3. Open `http://localhost:8080/finance-status` → **Finance Summary Updater**:
   - Confirm `Retirement Fund` is selectable in **Type of Fund**.
   - Add a `Retirement Fund` record (e.g., `NPS` or `Provident Fund`) and verify it appears in the **Records Table**.
4. Switch to **Index / Summary**:
   - Confirm `Retirement Fund` appears in **Fund-Type Progress**, **Asset Class Breakdown**, **Fund-Type Allocation** (with its dedicated color), and **Fund-Type Progress Over Time**, and contributes to **Gross Assets** and **Net Worth**.
