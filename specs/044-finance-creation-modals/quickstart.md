# Quickstart Validation Guide: Creation Modals

## Automated Validation

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls tests.test_finance_status_ui.TestFinanceStatusUI.test_finance_status_theme_toggle_consistency tests.test_finance_auth -v
```

## Manual UI Verification

1. Open `/finance` while authenticated and visit **Finance Summary Updater**: verify no inline "Add New Record" form is visible, click **+ Add New Record**, test dismissal (X, Cancel, Escape, backdrop), and submit a valid record to confirm modal closes and records refresh.
2. Visit **Config Mapping**: verify no inline "Add Asset Class / Type (One-to-Many)" form is visible, click **+ Add Asset Class / Type**, test dismissal (X, Cancel, Escape, backdrop), and submit a valid mapping to confirm modal closes and mappings refresh.
