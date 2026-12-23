# Research: Vehicle Loan Dynamic Future Schedule & One-Click Insert

## Decisions

### 1. Shared Anchor & Month Addition Helpers
- **Decision**: Extract `resolveVehicleLoanAnchorYearMonth(loan, payments)` and `addMonthsToYearMonth10(anchorYear, anchorMonth, offsetMonths)` so both `computeProjectedLastEmiDate()` and `generateProjectedVehicleLoanPayments()` share identical anchor resolution and year-rollover math.
- **Rationale**: Eliminates duplicated anchor/date logic (Code Quality guideline) and guarantees projected row dates always match `pendingLastEmiDate`.

### 2. Keeping `vehicleLoanPayments` Separate from Projected Rows
- **Decision**: Keep `vehicleLoanPayments` strictly containing database-persisted rows, and compute `projected = generateProjectedVehicleLoanPayments(vehicleLoanCache, vehicleLoanPayments)` inside `renderVehicleLoanPayments()`, passing `[...vehicleLoanPayments, ...projected]` to `sortRows(...)`.
- **Rationale**: Ensures `computeVehicleLoanMetrics()` never double-counts projected `Pending` rows or confuses them with persisted rows, while keeping table sorting and `empty-msg` handling seamless.

### 3. Tagging `isFirstProjected` Before Sorting
- **Decision**: Set `isProjected: true` on all generated rows and `isFirstProjected: idx === 0` during generation (chronological order) before passing the combined array to `sortRows()`.
- **Rationale**: Only the immediate next due installment receives the `Insert` button, even if the user reverses sort order.
