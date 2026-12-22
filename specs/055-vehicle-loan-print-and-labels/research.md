# Research: Vehicle Loan Print Action, Label Cleanup, and Payment Modal Auto-Interest

## Decisions

### 1. Print Styling Strategy
- **Decision**: Add `@media print` rules in `static/finance-status.css` and wire `#vehicle-loan-print-btn` to `window.print()` in `static/finance-status.js`.
- **Rationale**: `finance-status.html` loads `static/finance-status.css` and `static/shared-nav.css`. Adding `@media print` in `static/finance-status.css` ensures `.global-nav`, `header`, `.tabs`, `.toolbar-actions`, `.banner`, `.modal-overlay`, `.gold-scheme-actions`, `.tab-panel:not(.active)`, and action columns (`th:last-child, td:last-child` on `#vehicle-loan-payments-table`) are hidden when printing, producing a clean light-background document with readable dark text and `break-inside: avoid` on summary cards.
- **Alternatives considered**: Opening a separate print popup window or generating a server-side PDF — rejected as unnecessary complexity violating YAGNI (Principle V) and Minimalist Dependency Policy (Principle IV).

### 2. Label Cleanup Without Breaking JS Bindings
- **Decision**: Update only the visible heading text (`Stored Loan Details` -> `Loan Details`) and visible `<span class="gold-field-label">` text in `static/finance-status.html`, keeping all element IDs (`#vl-comp-principal`, `#vl-comp-interest`, `#vl-comp-total`, `#vl-comp-tx`, `#vl-pend-principal`, `#vl-pend-interest`, `#vl-pend-total`, `#vl-pend-tx`) unchanged.
- **Rationale**: Zero risk of breaking `renderVehicleLoanSummaryMetrics()` or existing JS bindings.

### 3. Auto-Interest Calculation & Manual Override
- **Decision**: Attach `input` event listeners on `vlPayEmi` and `vlPayPrincipal` calling `autoComputeVehicleLoanInterest()`. When both values are valid numbers (`emi > 0` and `principal >= 0`), set `vlPayInterest.value = Math.max(0, emi - principal).toFixed(2)`. Do not run `autoComputeVehicleLoanInterest()` during `openEditVehicleLoanPaymentModal()` so saved interest values remain intact until the user edits `EMI Amount` or `Principal Payment`.
- **Rationale**: Mirrors the Add Gold Purchase live calculation pattern while letting users manually adjust `Interest Payment` afterward without interference.
