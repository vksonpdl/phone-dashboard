# Feature Specification: Budget Planner Enhancements (Default Flag, Clone Budget, Payment Types, Summary Total)

**Feature Branch**: `059-budget-planner-enhancements`  
**Created**: 2027-01-01  
**Status**: Draft  
**Input**: User description: "Enhance the Budget Planner tab on the Finance Status Tracker dashboard in the Patoli MotoHub Flask application with four updates: Default column, Clone Budget button, remove Cash from Type of Payment, and Total row in Summary Table."

**Access Control Classification**: Login Required: Yes (resides inside the existing protected Finance Status Tracker UI and `/api/v1/finance/budget-planner` endpoints enforcing `@finance_auth_required`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Default Column & Removal of Cash Payment Type (Priority: P1)

As an authenticated user managing my monthly budget, I want a **Default** boolean flag (`Yes` / `No`) immediately to the right of `Category` in the Detailed Plan Table (and in the Add/Edit modal), and I want `Type of Payment` restricted to `Credit Card` and `Online Transaction` (removing `Cash`), so my budget items accurately reflect my active payment methods and recurring defaults.

**Why this priority**: Updates the core schema, validation, and Detailed Plan Table structure that Clone Budget and Summary Table depend on.

**Independent Test**: Open the Budget Planner tab, verify `Default` appears directly right of `Category` with a checkbox (`Yes`/`No`) defaulting to unchecked (`No`), verify `Type of Payment` dropdown only lists `Credit Card` and `Online Transaction`, and verify the API rejects `"Cash"` with HTTP `400` while persisting `isDefault` encrypted at rest.

**Acceptance Scenarios**:

1. **Given** the Detailed Plan Table is rendered, **When** inspecting the columns, **Then** `Default` appears immediately to the right of `Category` and renders a checkbox (`Yes`/`No`) defaulting to unchecked (`No`) for existing and newly created rows unless checked.
2. **Given** the user opens the Add/Edit Budget Item modal, **When** inspecting `Type of Payment`, **Then** only `Credit Card` and `Online Transaction` are selectable, and submitting `"Cash"` to the API returns HTTP `400`.

---

### User Story 2 - Clone Budget into Next Month (Priority: P2)

As a user planning next month's budget, I want a **Clone Budget** button directly to the left of **+ Add Budget Item** that copies my current month's Detailed Plan items into the next month (skipping any category already present in the target month), so I don't have to re-enter recurring budget items manually.

**Why this priority**: Eliminates repetitive monthly data entry while safely preserving any items already created in the target month.

**Independent Test**: Populate items in `2027-01` (with one overlapping category already in `2027-02`), click **Clone Budget** and confirm, and verify only missing categories are inserted into `2027-02` with `Paid = 0`, `Pending = Total`, and existing `2027-02` items left untouched.

**Acceptance Scenarios**:

1. **Given** the Budget Planner toolbar is displayed, **When** inspecting action buttons, **Then** **Clone Budget** sits directly to the left of **+ Add Budget Item**.
2. **Given** items exist in the selected `Planner for` month (`YYYY-MM`), **When** the user clicks **Clone Budget** and confirms, **Then** all items whose `Category` (case-insensitive trimmed) does not already exist in the next month (`YYYY-MM + 1 month`, rolling Dec -> Jan) are inserted into the next month with `Paid = 0` and `Pending = Total`, while duplicate categories in the target month remain untouched.

---

### User Story 3 - Summary Table Grand Total Row (Priority: P3)

As a user reviewing my payment-method totals, I want a **Total** footer row at the bottom of the Summary Table summing `Total`, `Paid`, and `Pending` across all payment types with the same Pending color coding, so I can see my overall monthly budget status at a glance.

**Why this priority**: Completes the Summary Table with an overall monthly rollup.

**Independent Test**: Add items across `Credit Card` and `Online Transaction` and verify the Summary Table bottom `Total` row displays exact sums for `Total`, `Paid`, and color-coded `Pending`.

**Acceptance Scenarios**:

1. **Given** the Summary Table has grouped rows, **When** rendered or sorted, **Then** a `Total` footer row stays at the bottom summing `Total`, `Paid`, and `Pending`, with `.bp-pending-due` when grand `Pending > 0` or `.bp-pending-settled` when `0`.

---

### Edge Cases

- What happens to legacy database rows created before the `is_default` column existed? When `is_default` is `NULL` or empty in the database, the backend deserializes `isDefault` as `False` without raising a decryption error.
- What happens when `Clone Budget` is clicked while `Planner for` is `2026-12`? The target month rolls cleanly to `2027-01`.
- What happens when `Summary Table` has 0 rows? The `Total` footer row shows `₹0.00` for `Total`, `Paid`, and settled `Pending`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Detailed Plan Table MUST include a `Default` column immediately to the right of `Category`, displaying a checkbox (`Yes` / `No`) defaulting to `false` (`No`) for existing and new items, and editable in the Add/Edit Budget Item modal.
- **FR-002**: The backend MUST persist `isDefault` (`is_default` column, Fernet-encrypted when stored, defaulting `NULL`/empty legacy rows to `False`) and return `isDefault` boolean in all `/api/v1/finance/budget-planner` item payloads.
- **FR-003**: A **Clone Budget** button (`#bp-clone-btn`) MUST be placed directly to the left of **+ Add Budget Item** (`#bp-add-btn`), prompting for confirmation and calling `POST /api/v1/finance/budget-planner/clone`.
- **FR-004**: `POST /api/v1/finance/budget-planner/clone` MUST enforce `@finance_auth_required`, copy items from `sourcePeriod` to `targetPeriod = sourcePeriod + 1 month` (rolling Dec -> Jan), match existing target categories case-insensitively (trimmed) to skip duplicates without modifying existing target records, and insert missing items with `paidAmount = 0.0`, `pendingAmount = totalAmount`, and Fernet-encrypted fields.
- **FR-005**: `"Cash"` MUST be removed from `Type of Payment` dropdown options in the UI and from server-side `PAYMENT_TYPES` validation (allowing only `"Credit Card"` and `"Online Transaction"`).
- **FR-006**: The Summary Table MUST include a `Total` footer row (`<tfoot>`) summing `Total`, `Paid`, and `Pending` across all grouped rows with `.bp-pending-due` / `.bp-pending-settled` styling on the grand total `Pending` cell.
- **FR-007**: `docs/api.md` MUST be updated to document `POST /api/v1/finance/budget-planner/clone`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `Default` column renders immediately right of `Category` with `Yes`/`No` checkbox and persists encrypted at rest.
- **SC-002**: Clicking **Clone Budget** copies missing categories to the next month with `Paid = 0` and skips case-insensitive duplicates.
- **SC-003**: `"Cash"` is absent from UI dropdowns and rejected with HTTP `400` by the backend.
- **SC-004**: Summary Table `Total` footer row accurately sums `Total`, `Paid`, and color-coded `Pending`.
