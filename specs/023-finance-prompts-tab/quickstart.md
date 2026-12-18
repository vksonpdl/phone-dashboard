# Quickstart Validation: Finance Tracker Reusable Prompts Tab

## 1. Automated Unit & UI Tests

Run from repository root:
```powershell
python -m unittest discover -s tests
```
Expected: All tests pass, including `tests/test_prompts.py` and `tests/test_finance_status_ui.py`.

## 2. End-to-End UI Verification

1. Open `http://localhost:8080/finance-status` → **Prompts** tab.
2. Add a multi-line prompt (with newlines and bullet points) using `<textarea>`, click **Add Prompt**, click **Cancel** (no save), then click **Add Prompt** → **Confirm** (saved and listed).
3. Click **Copy** on the prompt card and verify clipboard contains the exact multi-line text.
4. Click **Edit**, modify the title/text, click **Save** → **Confirm** (updated); test renaming to an existing title to verify duplicate-title error banner.
5. Click **Delete** → **Confirm** (removed).
6. Toggle Dark/Light mode and test **Print** button on **Prompts**.
