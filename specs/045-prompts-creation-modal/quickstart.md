# Quickstart Validation Guide: Prompts Creation Modal

## Automated Validation

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_finance_status_ui tests.test_prompts tests.test_finance_auth -v
```

## Manual UI Verification

1. Open `/finance` while authenticated and switch to the **Prompts** tab.
2. Verify no inline "Add New Prompt" form is visible and click **+ Add New Prompt** in the action bar.
3. Verify the modal opens cleanly on desktop and mobile, test dismissal (Close `×`, Cancel, Escape, backdrop), and confirm fields/banners reset.
4. Submit a valid prompt and confirm; verify the modal closes, a success banner appears on the Prompts tab, and the saved prompts list refreshes automatically.
