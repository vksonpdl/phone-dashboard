# Feature Specification: Vehicle Loan Print Action, Label Cleanup, and Payment Modal Auto-Interest

**Feature Branch**: `055-vehicle-loan-print-and-labels`  
**Created**: 2026-12-22  
**Status**: Draft  
**Input**: User description: "Refine the Vehicle Loan section of the Finance Status Tracker in the Patoli MotoHub Flask application by adding a Print action, streamlining section headers and attribute labels in the Loan Summary card, and improving the field order and automatic interest calculation in the Loan Payment Details pop-up modal."

**Access Control Classification**: Login Required: Yes (resides inside the existing protected Finance Status Tracker UI; no new public routes or unauthenticated endpoints introduced).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Print Vehicle Loan Summary and Payment History (Priority: P1)

As an authenticated user viewing the Vehicle Loan tab, I want a Print button directly to the left of the Refresh button so that I can print or save as PDF a clean, clutter-free report of my Loan Summary and Loan Payment History.

**Why this priority**: Printing or exporting the loan statement is a primary user action on the Vehicle Loan tab and requires dedicated print media styling so navigation, action bars, modals, and inactive tabs do not clutter the output.

**Independent Test**: Open the Vehicle Loan tab while authenticated, verify the Print button sits immediately to the left of Refresh, and verify print media rules hide navigation, action buttons, modals, and non-active tabs while showing Loan Summary and Loan Payment History cleanly.

**Acceptance Scenarios**:

1. **Given** the user is on the Vehicle Loan tab, **When** they inspect the tab action bar, **Then** a **Print** button is rendered directly to the left of the **Refresh** button and styled consistently with existing action buttons.
2. **Given** the user clicks the **Print** button, **When** the browser print dialog is triggered (`window.print()`), **Then** `@media print` rules hide global navigation, tab navigation, action bars, banners, modals, and non-active tabs so only the Vehicle Loan Summary and Loan Payment History render cleanly on standard page sizes.

---

### User Story 2 - Streamlined Loan Summary Section Header & Attribute Labels (Priority: P2)

As a user reviewing the Loan Summary card, I want Section 1 titled **Loan Details** and the **Completed** and **Pending** subsections in Section 2 to use concise unprefixed labels (**Principal Payment**, **Interest Payment**, **Total**, **Transactions**) so the card is cleaner and easier to scan.

**Why this priority**: Removes visual redundancy without altering any underlying calculations or edit-only permissions.

**Independent Test**: Load the Vehicle Loan tab and verify Section 1 displays the heading **Loan Details** with the **Edit** button, a horizontal divider separates Section 1 and Section 2, and both **Completed** and **Pending** subsections show **Principal Payment**, **Interest Payment**, **Total**, and **Transactions** with accurate live-calculated values.

**Acceptance Scenarios**:

1. **Given** the Vehicle Loan tab is displayed, **When** viewing Loan Summary Section 1, **Then** its heading reads **Loan Details** and the **Edit** button remains scoped exclusively to Section 1.
2. **Given** the horizontal divider separates Section 1 from Section 2, **When** viewing both the **Completed** and **Pending** subsections in Section 2, **Then** each displays the four labels **Principal Payment**, **Interest Payment**, **Total**, and **Transactions** while preserving all existing live calculation formulas.

---

### User Story 3 - Reordered Payment Fields & Automatic Interest Calculation in Modal (Priority: P3)

As a user adding or editing a loan payment in the Loan Payment Details pop-up modal, I want **Principal Payment** positioned directly above **Interest Payment**, and I want **Interest Payment** to auto-calculate as `max(0, EMI Amount - Principal Payment)` whenever I enter or change **EMI Amount** or **Principal Payment**, while still letting me manually override **Interest Payment** if needed.

**Why this priority**: Streamlines monthly payment entry by computing the interest portion automatically from EMI and principal, reducing manual arithmetic errors.

**Independent Test**: Open the Loan Payment Details modal, confirm field order is Payment Date → EMI Amount → Principal Payment → Interest Payment → Status → Notes, enter EMI Amount and Principal Payment, verify Interest Payment updates automatically to `max(0, EMI - Principal)` rounded to 2 decimal places, and confirm manual editing of Interest Payment is still allowed.

**Acceptance Scenarios**:

1. **Given** the Loan Payment Details modal is open (for Add or Edit), **When** inspecting the form field order, **Then** **Principal Payment** appears directly below **EMI Amount** and directly above **Interest Payment** (`Payment Date` → `EMI Amount` → `Principal Payment` → `Interest Payment` → `Status` → `Notes`).
2. **Given** the user enters or updates valid numeric values in **EMI Amount** and **Principal Payment**, **When** an `input` event fires on either field, **Then** **Interest Payment** automatically updates to `Math.max(0, emiAmount - principalPayment)` formatted to 2 decimal places.
3. **Given** **Interest Payment** was auto-populated, **When** the user manually edits the **Interest Payment** field, **Then** the user's manual value is preserved and submitted cleanly without being overwritten unless **EMI Amount** or **Principal Payment** is changed afterward.

---

### Edge Cases

- What happens when **Principal Payment** exceeds **EMI Amount**? **Interest Payment** auto-calculates to `0.00` (clamped via `Math.max(0, ...)`), never negative.
- What happens when **EMI Amount** or **Principal Payment** is cleared or non-numeric? Auto-calculation does not populate `NaN` or `"NaN"` into **Interest Payment**.
- What happens when opening the Edit modal for an existing payment row? Pre-populated **Interest Payment** from the saved record is preserved on open, and only recalculates if the user subsequently modifies **EMI Amount** or **Principal Payment**.
- What happens when printing while another Finance tab is active vs. Vehicle Loan tab? `@media print` hides non-active tabs (`:not(.active)`) and non-printable chrome so only the active Vehicle Loan view prints cleanly.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Vehicle Loan tab action bar MUST include a **Print** button positioned directly to the left of the **Refresh** button, styled consistently with existing action buttons.
- **FR-002**: Clicking the **Print** button MUST invoke `window.print()`, and CSS `@media print` rules MUST hide global navigation, Finance tab navigation, action buttons, status banners, modals, and inactive tab panels while formatting Loan Summary and Loan Payment History cleanly for standard page sizes.
- **FR-003**: Loan Summary Section 1 heading MUST be renamed from `Stored Loan Details` to `Loan Details`, keeping the **Edit** button exclusively in Section 1 and keeping the horizontal divider above Section 2.
- **FR-004**: Both the **Completed** and **Pending** subsections in Loan Summary Section 2 MUST replace prefixed labels (`Completed ...` / `Pending ...`) with `Principal Payment`, `Interest Payment`, `Total`, and `Transactions`, while keeping all existing calculation IDs, formulas, and live recalculation behavior intact.
- **FR-005**: The Loan Payment Details pop-up modal MUST order its fields as: `Payment Date`, `EMI Amount`, `Principal Payment`, `Interest Payment`, `Status`, `Notes`.
- **FR-006**: Changing **EMI Amount** or **Principal Payment** in the Loan Payment Details modal MUST automatically compute and set **Interest Payment** to `Math.max(0, emiAmount - principalPayment).toFixed(2)` when both inputs are valid non-negative numbers, while allowing manual override of **Interest Payment** at any time.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: **Print** button sits directly to the left of **Refresh** in the Vehicle Loan action bar and triggers `window.print()` with clean `@media print` layout rules.
- **SC-002**: Loan Summary Section 1 displays heading **Loan Details**, and Section 2 **Completed** and **Pending** subsections display the 4 unprefixed labels (`Principal Payment`, `Interest Payment`, `Total`, `Transactions`) with zero regression in live metric calculations.
- **SC-003**: Loan Payment Details modal places **Principal Payment** directly above **Interest Payment** and auto-populates `Interest Payment = max(0, EMI Amount - Principal Payment)` to 2 decimal places on input changes while preserving manual override capability.

## Assumptions

- Existing backend `/api/v1/finance/vehicle-loan` and `/api/v1/finance/vehicle-loan/payments` endpoints and database schemas require no changes because only UI layout, labels, print styles, modal field order, and client-side auto-interest calculation are modified.
- All existing authentication (`@finance_auth_required`, `@login_required`, `X-CSRFToken`), Fernet encryption, and clickable column-header sorting remain unchanged.
