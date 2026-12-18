# Interface Contracts: Finance UI Table, Theme Toggle & Print

## 1. Header Theme Toggle
- `#theme-toggle-btn` toggles `document.documentElement.dataset.theme` between `"dark"` (default) and `"light"`, persists to `localStorage`, and updates button label/ARIA state.

## 2. Finance Summary Updater Tabular Mappings
- `#updater-allowed-mappings` (`<tbody>`) renders `Type of Fund` and `Allowed Asset Class / Type(s)` rows inside `.table-wrap` without altering `/api/v1/financial-status/mappings` fetching or `syncUpdaterAddDropdowns()`.

## 3. Print Buttons Across All 3 Tabs
- **Summary**: `#print-summary-btn` immediately left of `#refresh-summary-btn`.
- **Finance Summary Updater**: `#print-updater-btn` immediately left of `#updater-refresh-btn`.
- **Config Mapping**: `#print-config-btn` immediately left of `#config-refresh-btn`.
- `@media print` hides `.tabs`, `#theme-toggle-btn`, `.btn-print`, refresh buttons, `.chart-readout`, `#chart-range-select`, `#updater-add-form`, `#config-add-form`, `.modal-backdrop`, `.banner`, and table `Actions` columns.
