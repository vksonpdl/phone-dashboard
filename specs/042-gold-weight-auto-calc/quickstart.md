# Quickstart Validation Guide: Gold Purchase Auto-Calculated Weight

## Prerequisites

- Python virtual/system environment with Flask, Flask-Login, Flask-WTF, and `unittest` available.
- Existing Finance Status Tracker configuration (`.env` with `FINANCE_USER`, `FINANCE_PASS_HASH`, `FINANCE_API_TOKEN`, `DATABASE_URL` when testing against live PostgreSQL).

## Automated Validation

Run the targeted unit and UI test suites:

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_gold_purchase tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls tests.test_finance_auth -v
```

Expected outcomes:
- `POST` and `PUT` on `/api/v1/finance/gold-purchase/entries` without `weightGrams` compute and return `round(purchaseAmount / goldRate, 4)`.
- Any client-supplied `weightGrams` is ignored in favor of `round(purchaseAmount / goldRate, 4)`.
- Zero, negative, missing, or non-numeric `purchaseAmount` or `goldRate` returns HTTP 400 JSON without division-by-zero errors.
- `static/finance-status.html` no longer contains an editable `#gold-add-weight` input, and instead renders the read-only `#gold-add-weight-preview` element.

## Manual UI Verification

1. Open `/finance` and sign in, then switch to the **Gold Purchase** tab.
2. Confirm **Add Gold Purchase** has no editable Weight (g) input box and displays `0.0000 g` in the read-only **Weight (g)** preview.
3. Enter `15000` for **Purchase Amount** and `7500` for **Gold Rate (Per Gram)**; confirm the live preview immediately updates to `2.0000 g`.
4. Submit the form, confirm in the confirmation modal, and verify the new row and footer total reflect `2.0000 g`.
5. Attempt submitting `0` or `-100` for Purchase Amount or Gold Rate; confirm submission is blocked with a clear validation banner.
