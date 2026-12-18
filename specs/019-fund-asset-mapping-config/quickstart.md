# Quickstart Validation: Fund-to-Asset Mapping & Config Tab

## 1. Automated Tests

Run from repository root:
```powershell
python -m unittest discover -s tests
```
Expected: All unit and UI tests pass, including mapping seed/validation, `GET`/`POST /mappings`, `PATCH /asset-classes/<id>/status`, **Summary** tab rename, **Allowed Type of Fund - Asset Class / Type mapping** section, and **Config Mapping** tab assertions.

## 2. End-to-End UI & API Verification

1. Open `http://localhost:8080/finance-status`:
   - Confirm tabs are **Summary**, **Finance Summary Updater**, and **Config Mapping**.
2. In **Finance Summary Updater**:
   - Confirm **"Allowed Type of Fund - Asset Class / Type mapping"** appears above **Add New Record** with all 16 active pairs.
   - Select a `Type of Fund` and verify **Asset Class / Type** only shows active mapped options not already recorded for the selected Period.
   - For a Period where all allowed combinations exist, verify **Add New Record** is disabled with an explanatory message.
3. In **Config Mapping**:
   - Add a new `Asset Class / Type` mapped to multiple `Type of Fund` values and verify it appears in **Finance Summary Updater**.
   - Soft delete an `Asset Class / Type`, verify it remains visible as `Inactive` in **Config Mapping**, is absent from **Add New Record**, and is rejected by `POST /api/v1/financial-status`; then click **Re-activate** and verify it becomes available again.
