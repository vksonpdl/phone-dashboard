# Quickstart Validation Guide: Gold Purchase Modal & Auto-Calculated Weight

## Automated Validation

Run the targeted unit and UI test suites:

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_gold_purchase tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls tests.test_finance_auth -v
```

Expected outcomes:
- `POST` and `PUT` on `/api/v1/finance/gold-purchase/entries` without `weightGrams` compute and return `round(purchaseAmount / goldRate, 4)`.
- Any client-supplied `weightGrams` is ignored in favor of `round(purchaseAmount / goldRate, 4)`.
- Zero, negative, missing, or non-numeric `purchaseAmount` or `goldRate` returns HTTP 400 JSON without division-by-zero errors.
- `static/finance-status.html` renders `#gold-open-add-modal-btn` and `#gold-add-modal` instead of an inline form, has no `#gold-add-weight` input, and displays `#gold-add-weight-preview`.

## Manual UI Verification

1. Open `/finance` while authenticated and switch to the **Gold Purchase** tab.
2. Confirm no inline Add Gold Purchase form is visible and click **Add Gold Purchase** in the tab action bar.
3. Verify the modal opens cleanly on desktop and mobile viewports, and test dismissing via **×**, **Cancel**, **Escape**, and clicking the backdrop.
4. Reopen the modal, enter `15000` for **Purchase Amount** and `7500` for **Gold Rate (Per Gram)**, and confirm **Weight (g)** previews `2.0000 g` live.
5. Submit and confirm; verify the modal closes and resets automatically, a success banner appears on the Gold Purchase tab, and the history table and totals refresh without reloading the page.
