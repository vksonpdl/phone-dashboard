# Quickstart Validation: Finance Dashboard Charts Layout

## 1. Automated UI Tests

Run from repository root:
```powershell
python -m unittest discover -s tests
```
Expected: All tests pass, including `tests/test_finance_status_ui.py` verifying `Fund Type Allocation`, `Asset Class Type Allocation`, `#chart-asset-allocation`, and DOM ordering (`charts-row` → `chart-trend` → `Fund-Type Progress`).

## 2. Visual & Interactive Verification

1. Start the application and open `http://localhost:8080/finance-status` (**Index / Summary**).
2. Confirm **Fund Type Allocation** (left) and **Asset Class Type Allocation** (right) sit side by side in a 50:50 row.
3. Confirm **Fund-Type Progress Over Time** spans the full width directly below both allocation charts and above **Fund-Type Progress**.
4. Hover and click slices/legend items in both allocation charts to verify value and percentage readouts, and switch Periods to confirm both charts update.
