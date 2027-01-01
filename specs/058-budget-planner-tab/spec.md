# Feature Specification: Budget Planner Tab in Finance Status Tracker

**Feature Branch**: `058-budget-planner-tab`  
**Created**: 2026-12-31  
**Status**: Draft  
**Input**: User description: "Create a new tab called 'Budget Planner' under the Finance Status Tracker in the Patoli MotoHub Flask application, secured in full alignment with the existing Finance Status Tracker security architecture, with Planner Period Selector ('Planner for'), dynamically generated Summary Table grouped by Type of Payment, CRUD-enabled Detailed Plan Table, and encrypted REST API."

**Access Control Classification**: Login Required: Yes (new tab inside the protected Finance Status Tracker UI and new `/api/v1/finance/budget-planner` endpoints enforcing `@finance_auth_required`, Flask-Login session + CSRF, or `FINANCE_API_TOKEN` Bearer auth).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Select "Planner for" Period & Manage Budget Line Items (CRUD) (Priority: P1)

As an authenticated user, I want a **Budget Planner** tab with a **Planner for** selector (offering the current month & year and upcoming month & year) and a **Detailed Plan Table** supporting Add, Edit, and Delete for budget items scoped to that period, so I can plan and track my monthly expenses and investments securely.

**Why this priority**: Provides the core period-scoped budget data entry and persistence required by all other Budget Planner views.

**Independent Test**: Open the Budget Planner tab while authenticated, select either the current month or upcoming month in **Planner for**, add a budget line item (`Category`, `Total`, `Paid`, auto-calculated `Pending`, `Type of Payment`, `Type of Spend`), verify it persists encrypted at rest and reloads cleanly, then edit and delete it.

**Acceptance Scenarios**:

1. **Given** the user is authenticated on Finance Status Tracker, **When** they click the **Budget Planner** tab, **Then** the **Planner for** control presents the current month & year and the upcoming month & year (defaulting to the current month & year) and loads the Detailed Plan Table for that `YYYY-MM` period.
2. **Given** the user adds or edits a budget item with `Category`, `Total`, `Paid`, `Type of Payment` (`Cash` | `Credit Card` | `Online Transaction`), and `Type of Spend` (`Investment` | `Expense`), **When** typing `Total` and `Paid`, **Then** `Pending` auto-calculates in real time as `Total - Paid` (read-only), and confirming save persists the encrypted record via `/api/v1/finance/budget-planner`.
3. **Given** a row exists in the Detailed Plan Table, **When** the user clicks **Delete** and confirms, **Then** the row is removed from the database and the table refreshes immediately.

---

### User Story 2 - Dynamically Generated Summary Table Grouped by Type of Payment (Priority: P2)

As a user managing my monthly budget, I want a **Summary Table** above or alongside my detailed rows that dynamically groups all Detailed Plan items by **Type of Payment** and shows summed `Total`, `Paid`, and color-coded `Pending` balances in real time, so I immediately see how much remains pending per payment method.

**Why this priority**: Gives an instant payment-method breakdown without manual spreadsheet formulas.

**Independent Test**: Add or edit rows in the Detailed Plan Table across `Cash`, `Credit Card`, and `Online Transaction`, and verify the Summary Table updates immediately with accurate sums and color-coded `Pending` indicators (warning/amber when `> 0`, success/green when `0`).

**Acceptance Scenarios**:

1. **Given** the Detailed Plan Table contains items across one or more `Type of Payment` values, **When** items load or change, **Then** the Summary Table dynamically groups rows by `Type of Payment` and displays accurate sums for `Total`, `Paid`, and `Pending`.
2. **Given** a payment type group has `Pending > 0`, **When** rendered in the Summary Table or Detailed Plan Table, **Then** the `Pending` cell is styled with a warning/amber indicator; when `Pending == 0`, it is styled with a success/green indicator.

---

### User Story 3 - Security, Encryption at Rest, Input Validation & Table Sorting (Priority: P3)

As the application owner, I want all Budget Planner endpoints protected by `@finance_auth_required`, sensitive fields encrypted at rest with Fernet, strict server-side enum/numeric/period validation, XSS-safe UI rendering, and clickable column-header sorting on both tables.

**Why this priority**: Enforces Patoli MotoHub's security architecture and constitution standards (Principles XI, XIII, XIV).

**Independent Test**: Call `/api/v1/finance/budget-planner` unauthenticated (expect HTTP `401`), send invalid enums/negative amounts/bad `YYYY-MM` (expect HTTP `400`), inspect raw DB rows to confirm `gAAAAA...` Fernet ciphertext, and verify clickable column-header sorting on both Summary and Detailed Plan tables.

**Acceptance Scenarios**:

1. **Given** an unauthenticated request to `/api/v1/finance/budget-planner`, **When** any method (`GET`, `POST`, `PUT`, `DELETE`) is called, **Then** the API returns HTTP `401` JSON.
2. **Given** a valid `POST`/`PUT` payload, **When** persisted to the database, **Then** `category`, `total_amount`, `paid_amount`, `pending_amount`, `payment_type`, and `spend_type` are stored as Fernet ciphertext (`gAAAAA...`) and decrypted only on authorized reads.
3. **Given** invalid `plannerPeriod` (not `YYYY-MM`), negative numbers, or invalid `Type of Payment` / `Type of Spend`, **When** submitted to the API, **Then** the API returns HTTP `400` JSON with a clear validation error.

---

### Edge Cases

- What happens when `Paid` exceeds `Total` (e.g. overpayment)? `Pending = round(total - paid, 2)` is computed cleanly; if `Pending <= 0`, it displays settled/green styling (`<= 0` settled vs `> 0` pending).
- What happens when no items exist for the selected `Planner for` period? Both the Summary Table and Detailed Plan Table render clean empty-state messages without errors.
- What happens when `Category` contains HTML characters like `<script>alert(1)</script>`? All table cells render via `textContent` (never `innerHTML`) to prevent XSS.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Finance Status Tracker UI MUST include a **Budget Planner** tab (`#tab-btn-budget-planner` / `#tab-budget-planner`) matching the existing tab bar and dark/light theme.
- **FR-002**: The Budget Planner tab MUST include a **Planner for** selector presenting two selectable options: the current month & year and the upcoming month & year (e.g. `December 2026` / `2026-12` and `January 2027` / `2027-01`), defaulting to the current month & year.
- **FR-003**: The Budget Planner tab MUST render a dynamically generated **Summary Table** grouped by `Type of Payment` with columns `Type of Payment`, `Total`, `Paid`, and `Pending`, updating in real time whenever Detailed Plan rows load or change.
- **FR-004**: Both the Summary Table and Detailed Plan Table MUST highlight `Pending` values with visual color coding (warning/amber when `> 0`, success/green when `0` / settled) and MUST support type-aware clickable column-header sorting (`▲` / `▼`) per Constitution Principle XIV.
- **FR-005**: The **Detailed Plan Table** MUST support full CRUD (Add, Edit, Delete) scoped to the selected `Planner for` period, with columns `Category`, `Total`, `Paid`, `Pending` (read-only auto-calculated `Total - Paid`), `Type of Payment` (`Cash`, `Credit Card`, `Online Transaction`), and `Type of Spend` (`Investment`, `Expense`), with confirmation popups on mutations.
- **FR-006**: Backend endpoints under `/api/v1/finance/budget-planner` MUST enforce `@finance_auth_required`, encrypt `category`, `total_amount`, `paid_amount`, `pending_amount`, `payment_type`, and `spend_type` at rest using `modules/finance_crypto.py` (Fernet), validate `YYYY-MM`, non-negative numbers, and allowed enums server-side, and compute `pending` authoritatively on the server.
- **FR-007**: `docs/api.md` MUST be updated to document all `/api/v1/finance/budget-planner` endpoints per Constitution Principle XIII.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can switch between current and upcoming months in **Planner for** and perform full Add, Edit, and Delete operations on budget items scoped to that month.
- **SC-002**: The Summary Table dynamically reflects exact per-payment-type sums (`Total`, `Paid`, `Pending`) with clear `> 0` vs `0` color coding.
- **SC-003**: Unauthenticated API calls return `401`, invalid payloads return `400`, all 6 sensitive columns store Fernet ciphertext (`gAAAAA...`) at rest, and UI rendering escapes all user input via `textContent`.

## Assumptions

- Auto-creating the `budget_planner_items` table on first access via `_ensure_schema(conn)` matches `modules/vehicle_loan.py` and `modules/gold_purchase.py`.
- Reusing `setupModalDialog` + `requestConfirmation` for Add/Edit/Delete matches existing Finance Status Tracker tabs and satisfies Constitution Principle VIII.
