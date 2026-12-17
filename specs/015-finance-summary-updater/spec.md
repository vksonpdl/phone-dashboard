# Feature Specification: Finance Summary Updater Tab

**Feature Branch**: `015-finance-summary-updater`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "Restructure the Add Finance Summary tab in the Finance Status Tracker and rename it to 'Finance Summary Updater' with: Global Period Dropdown (current Year-Month + distinct year_month values deduplicated and sorted descending, default current Year-Month, auto-reloading data on change), Records Table (type_of_fund, asset_class_type, current_status, Edit & Delete actions, empty state), Row Actions (Edit current_status supporting positive/zero/negative by id updating last_updated_time; Delete by id), Add New Record (for selected Period using type_of_fund & asset_class_type dropdowns, duplicate prevention with clear error message)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Global Period Dropdown & Period Records Table (Priority: P1)

A user opens the renamed **Finance Summary Updater** tab on `/finance-status` and sees a global **Period** (`Year-Month`) dropdown at the top, defaulted to the current `Year-Month` and populated with the current `Year-Month` merged with all distinct recorded `Year-Month` values in descending order. Below it, the user sees all recorded snapshots for the selected period (or a clear empty-state message if none exist), and changing the period automatically reloads the table.

**Why this priority**: Scoping the updater tab to a single selected Period gives users immediate visibility into what is already recorded for a month before editing, deleting, or adding entries.

**Independent Test**: Can be tested by opening the **Finance Summary Updater** tab, verifying the Period dropdown defaults to the current `Year-Month` and lists all distinct recorded months newest-first, verifying the table shows matching records (`Type of Fund`, `Asset Class / Type`, `Current Status`, `Actions`), and switching periods to confirm automatic reload and empty-state display for unrecorded periods.

**Acceptance Scenarios**:

1. **Given** snapshots exist for multiple months, **When** the user opens **Finance Summary Updater**, **Then** the global Period dropdown contains the current `Year-Month` plus all distinct recorded `Year-Month` values, deduplicated and sorted descending (newest first), with the current `Year-Month` selected by default.
2. **Given** records exist for the selected Period, **When** the tab loads or the Period changes, **Then** the records table displays all matching entries with `Type of Fund`, `Asset Class / Type`, `Current Status`, and `Actions` (`Edit` and `Delete`).
3. **Given** no records exist for the selected Period, **When** the tab loads or the Period changes, **Then** a clear empty-state message is displayed in place of table rows.

---

### User Story 2 - Edit & Delete Existing Records (Priority: P2)

A user wants to update an existing record's `Current Status` (supporting positive, zero, and negative values) or delete an erroneous record directly from the **Finance Summary Updater** table, with changes reflected immediately in both **Finance Summary Updater** and **Index / Summary**.

**Why this priority**: Users frequently need to adjust monthly balances or remove mistakes without leaving the updater tab.

**Independent Test**: Can be tested by clicking **Edit** on a row, entering a new positive, zero, or negative balance, saving, and verifying the updated balance and refreshed table; and by clicking **Delete** on a row and verifying the record is removed and the table refreshes.

**Acceptance Scenarios**:

1. **Given** a record row in **Finance Summary Updater**, **When** the user clicks **Edit**, changes `Current Status` (e.g., to `-50000`, `0`, or `165000`), and saves, **Then** the record is updated by its identifier with a refreshed `last_updated_time`, the table reloads, and **Index / Summary** reflects the change.
2. **Given** a record row in **Finance Summary Updater**, **When** the user clicks **Delete**, **Then** the record is removed by its identifier, the table reloads, and **Index / Summary** reflects the removal.

---

### User Story 3 - Add New Record for Selected Period with Duplicate Prevention (Priority: P3)

A user wants to add a new financial status record for the **currently selected Period** in the global dropdown by choosing `Type of Fund` and `Asset Class / Type` from lookup dropdowns and entering `Current Status` (positive, zero, or negative), with duplicate `(Year-Month, Type of Fund, Asset Class / Type)` entries rejected with a clear error message.

**Why this priority**: Adding new entries scoped to the active Period streamlines monthly data entry while preventing accidental duplicates.

**Independent Test**: Can be tested by selecting a Period, choosing `Type of Fund` and `Asset Class / Type`, entering `Current Status`, submitting, and verifying the new record appears in the records table; then attempting to add the same combination again and verifying a clear duplicate error message is displayed.

**Acceptance Scenarios**:

1. **Given** the user selects `Type of Fund`, `Asset Class / Type`, and enters a valid integer `Current Status` (including negative values) and submits, **When** no record exists for `(selected Period, Type of Fund, Asset Class / Type)`, **Then** the record is saved, a success status message is shown, and both the records table and **Index / Summary** refresh.
2. **Given** a record already exists for `(selected Period, Type of Fund, Asset Class / Type)`, **When** the user attempts to add another record with the same combination, **Then** the system rejects the duplicate and displays a clear error message without modifying existing records.

---

### Edge Cases

- What happens when the current `Year-Month` has no records in the database yet? The current `Year-Month` must still appear at the top of the Period dropdown as the default selection, and the records table must show the empty-state message.
- What happens when the user cancels an inline **Edit**? The row returns to its display state without modifying data.
- What happens when the database or backend is unavailable (`503`) during load, add, edit, or delete? A clear error banner is displayed without crashing the SPA.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The second tab in `/finance-status` MUST be renamed from **Add Finance Summary** to **Finance Summary Updater**.
- **FR-002**: **Finance Summary Updater** MUST display a global **Period** (`Year-Month`) dropdown at the top, populated with the current `Year-Month` merged with all distinct `Year-Month` values from stored snapshots, deduplicated and sorted descending (newest first), defaulting to the current `Year-Month`.
- **FR-003**: Changing the global **Period** dropdown MUST automatically reload the records table for the newly selected period.
- **FR-004**: The **Records Table** MUST display all snapshots matching the selected Period (`Type of Fund`, `Asset Class / Type`, `Current Status`, and `Actions`: `Edit`, `Delete`), or an empty-state message when no records exist for that period.
- **FR-005**: The **Edit** action MUST allow modifying `Current Status` (supporting positive, zero, and negative integers) for that record's identifier, refreshing `last_updated_time`, and reloading both the updater table and **Index / Summary**.
- **FR-006**: The **Delete** action MUST remove the record by its identifier and reload both the updater table and **Index / Summary**.
- **FR-007**: The **Add New Record** section MUST insert a new record for the currently selected global Period using `Type of Fund` and `Asset Class / Type` lookup dropdowns and a signed integer `Current Status` input, enforcing `(year_month, type_of_fund, asset_class_type)` uniqueness and displaying a clear error message if a duplicate is attempted.

### Key Entities

- **Updater Period Scope**: Selected `Year-Month` driving both the **Records Table** filter and the `yearMonth` value for **Add New Record**.
- **Financial Snapshot Row**: Stored record (`id`, `yearMonth`, `typeOfFund`, `assetClassType`, `financialStatus`) editable and deletable by `id`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Opening **Finance Summary Updater** defaults to the current `Year-Month` and lists 100% of distinct recorded months plus the current month in descending order.
- **SC-002**: Users can add, edit (including negative/zero values), and delete records for the selected Period with immediate table and **Index / Summary** synchronization.
- **SC-003**: 100% of duplicate `(year_month, type_of_fund, asset_class_type)` add attempts are blocked and display a clear error message.

## Assumptions

- Existing backend endpoints (`GET /api/v1/financial-status`, `POST /api/v1/financial-status`, `PUT /api/v1/financial-status/<id>`, `DELETE /api/v1/financial-status/<id>`, `GET /api/v1/financial-status/lookups`) already provide all required operations.
- Consistent with Project Constitution Principle VI (Documentation Synchronization), `docs/features.md` will be updated to reflect the renamed **Finance Summary Updater** tab and its Period-scoped CRUD workflow.
