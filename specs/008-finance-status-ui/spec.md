# Feature Specification: Finance Status SPA UI

**Feature Branch**: `008-finance-status-ui`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "generate a UI under finance-status URL/path this should be a SPA (single page app) with the below Tab: #1) Index/Summary - retrieve the details via GET /api/v1/financial-status API and present some finance metrics including progress - ref how I'm showing the progress in the index sheet of the excel file from DONOTCHECKIN; #2) Expose a UI to add the Finance Summary (should invoke POST /api/v1/financial-status API) and return the status of API call - type_of_fund should be a dropdown and get the values from type_of_fund table, asset_class_type also should be a dropdown and get the values from asset_class_type table"

## Clarifications

### Session 2026-12-17

- Q: Should the main Phone Dashboard (`/`) include a navigation link to `/finance-status` (and a back link from `/finance-status` to `/`), or should `/finance-status` be accessed only via direct URL? → A: Keep `/finance-status` accessible only by direct URL (no changes to `/`).
- Q: Should the Index / Summary tab be read-only for viewing metrics and progress, or should it also include inline edit and delete actions on existing records? → A: Read-only summary & progress view (matches the two requested tabs).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Index / Summary Tab with Financial Metrics & Progress (Priority: P1)

A user navigates to the `/finance-status` page and views the **Index / Summary** tab in a single-page application (SPA) to see their overall financial position, fund-type breakdowns, and month-over-month progress modeled after the `index` sheet in their tracking workbook.

**Why this priority**: Viewing consolidated balances and month-over-month progress is the primary reason users open the financial tracker.

**Independent Test**: Can be fully tested by opening `/finance-status` with recorded monthly snapshots available and verifying that the Index / Summary tab loads live data, displays total net worth, fund-type subtotals, and month-over-month balance changes (`Current Status` and `Savings`/delta), and switches months without reloading the page.

**Acceptance Scenarios**:

1. **Given** monthly financial snapshots exist across two or more months, **When** the user opens `/finance-status`, **Then** the **Index / Summary** tab is active by default and displays overall net total, subtotals by `Type of Fund` (`Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, `Fixed`), and month-over-month progress (current month total, previous month total, and net change).
2. **Given** a month has both positive assets and negative liabilities (e.g., Credit Card debt), **When** summary totals and progress are calculated, **Then** negative values are netted into the totals and visually distinguished from positive balances.
3. **Given** the user wants to inspect a different month or see detailed line items, **When** they select a reporting period or view the breakdown table, **Then** each `(Type of Fund, Asset Class/Type)` row shows its current status and month-over-month change without a full page reload.

---

### User Story 2 - Add Finance Summary Tab with Dynamic Lookup Dropdowns (Priority: P2)

A user switches to the **Add Finance Summary** tab within the same `/finance-status` SPA to enter one or more monthly financial snapshots using dropdowns populated from the database's lookup tables, submits them in a single batch, and sees the exact outcome status of the submission.

**Why this priority**: Users need a convenient, error-resistant way to enter monthly snapshots directly in the browser without crafting manual requests.

**Independent Test**: Can be tested by switching to the **Add Finance Summary** tab, verifying `Type of Fund` and `Asset Class/Type` dropdowns are populated from the stored lookup tables, adding one or more rows (including positive and negative balances), submitting, and verifying the status banner reports success or failure while updating the summary tab.

**Acceptance Scenarios**:

1. **Given** the user switches to the **Add Finance Summary** tab, **When** the tab initializes, **Then** the `Type of Fund` dropdown contains the values from the `Type of Fund` lookup table and the `Asset Class/Type` dropdown contains the values from the `Asset Class/Type` lookup table.
2. **Given** the user fills in one or more snapshot rows (`Year & Month` in `YYYY-MM` format, `Type of Fund`, `Asset Class/Type`, and signed integer `Financial Status`) and submits, **When** the submission succeeds, **Then** a clear success status message is displayed and the **Index / Summary** tab reflects the newly added records without a page reload.
3. **Given** the user submits invalid input, an empty batch, or a duplicate `(Year & Month, Type of Fund, Asset Class/Type)` combination, **When** the submission is rejected, **Then** a clear error status message explaining the reason is displayed and the user's entered rows are preserved for correction.

---

### Edge Cases

- What happens when no financial snapshots have been recorded yet? The Index / Summary tab must display a clear empty-state message prompting the user to add their first snapshot in the Add Finance Summary tab.
- What happens when only a single month of data exists (no prior month for comparison)? Month-over-month progress/delta indicators must display `"—"` or `"N/A"` rather than a misleading zero or error.
- What happens when the backend or database is unavailable while loading the summary, loading dropdown options, or submitting records? The UI must display a clear error notification with a retry option and remain responsive.
- What happens when the user adds multiple rows in the Add Finance Summary tab before submitting? They must be able to add/remove rows in the form and submit the entire list in one atomic operation.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The application MUST expose a standalone Single-Page Application (SPA) at the `/finance-status` path (accessed directly by URL without modifying the existing `/` dashboard) with client-side tab switching (no full-page reloads) between **Index / Summary** and **Add Finance Summary**.
- **FR-002**: The **Index / Summary** tab MUST be a read-only view that retrieves financial snapshot records from the backend and computes/displays summary metrics modeled on the `index` sheet:
  - Overall Net Total for the selected/latest month
  - Subtotals grouped by `Type of Fund`
  - Month-over-month progress (absolute change and direction/percentage where applicable, comparing selected month against the immediately preceding recorded month)
  - Detailed line-item breakdown showing `(Type of Fund, Asset Class/Type)`, current balance, and month-over-month change
- **FR-003**: The **Index / Summary** tab MUST allow the user to select or switch between available `Year & Month` periods and refresh data on demand.
- **FR-004**: The **Add Finance Summary** tab MUST populate the `Type of Fund` dropdown dynamically from the persisted `Type of Fund` lookup table and the `Asset Class/Type` dropdown dynamically from the persisted `Asset Class/Type` lookup table.
- **FR-005**: The **Add Finance Summary** tab MUST allow users to compose a list of one or more financial snapshot entries (add/remove rows, specify `Year & Month`, `Type of Fund`, `Asset Class/Type`, and positive/zero/negative integer `Financial Status`) and submit them as a batch.
- **FR-006**: After submission, the **Add Finance Summary** tab MUST display the clear status of the operation (success confirmation with created count, or detailed validation/conflict/service-unavailable error message) without clearing the user's inputs on failure.
- **FR-007**: Upon a successful submission, the SPA MUST refresh the **Index / Summary** data so newly added snapshots appear immediately when switching tabs.

### Key Entities

- **Finance Summary View**: Aggregated metrics derived from monthly snapshots for a selected period and its preceding period (Net Total, Fund-Type Subtotals, Month-over-Month Delta, and Line-Item Breakdown).
- **Batch Entry Draft**: A user-composed list of one or more snapshot rows (`yearMonth`, `typeOfFund`, `assetClassType`, `financialStatus`) validated and submitted together.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can open `/finance-status`, switch between **Index / Summary** and **Add Finance Summary** tabs, and inspect monthly progress metrics with zero full-page reloads.
- **SC-002**: 100% of dropdown options in **Add Finance Summary** match the live values stored in the `Type of Fund` and `Asset Class/Type` lookup tables.
- **SC-003**: Users can compose and submit a multi-row monthly snapshot batch and see the exact submission status within 2 seconds of server response.
- **SC-004**: Month-over-month progress calculations match the difference between the selected month's balances and the immediately preceding month's balances with 100% arithmetic accuracy.

## Assumptions

- The `/finance-status` SPA consumes the endpoints delivered in `006-monthly-financial-status` (`GET /api/v1/financial-status`, `POST /api/v1/financial-status`, and `GET /api/v1/financial-status/lookups`).
- Consistent with Project Constitution Principle II (Lightweight Vanilla Frontend), the SPA will be built with plain HTML, CSS, and vanilla JavaScript without heavy frontend build tools or frameworks.
- Consistent with Project Constitution Principle VI (Documentation Synchronization), implementing this UI will include reviewing and updating `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md`.
