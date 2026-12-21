# Quickstart Validation Guide: Gold Purchase Dual-Axis Chart

## Automated Validation

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_finance_status_ui tests.test_gold_purchase -v
```

## Manual UI Verification

1. Open `/finance` while authenticated and switch to the **Gold Purchase** tab.
2. Verify the **Gold Purchase Trend** chart card appears directly above **Gold Purchase Details**.
3. With 0 entries, verify a clean empty-state message renders without errors.
4. Add entries via **+ Add Gold Purchase**; verify bars (left Y-axis, ₹) and line+markers (right Y-axis, g) update immediately in chronological order, and hovering/tapping displays Date, Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g).
