# Phase 0 Research: Loan Summary Subsections & Pending Recalculation

## Decisions

### 1. Visual Separation with `<hr class="loan-summary-divider" />`
- **Decision**: Rename Section 1 header to **Stored Loan Details** (with `#vehicle-loan-edit-btn` inside `.gold-scheme-actions`), insert `<hr class="loan-summary-divider" />` below `#vehicle-loan-grid`, and wrap the read-only Completed & Pending grids inside `<div id="vehicle-loan-calculated-section">` with a **Calculated Payment Breakdown** subheader and zero edit/delete buttons.
- **Rationale**: Makes the boundary between editable stored terms and auto-calculated metrics unmistakable.

### 2. Robust Numeric Parsing & Immediate State Sync
- **Decision**: Add `parseNumericValue(val)` stripping `₹`, `,`, and whitespace before `Number(...)` so `computeVehicleLoanMetrics()` handles both numbers and formatted strings cleanly. Ensure `POST`, `PUT`, and `DELETE` payment handlers update `vehicleLoanPayments` immediately and call `renderVehicleLoanPayments()` (which invokes `renderVehicleLoanSummaryMetrics()`) in addition to `await loadVehicleLoan()`.
- **Rationale**: Guarantees real-time recalculation even before/during background re-fetch, and eliminates any `NaN` from formatted strings.
