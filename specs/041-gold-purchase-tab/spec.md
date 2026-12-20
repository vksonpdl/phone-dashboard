# Feature Specification: Gold Purchase Tab in Finance Status Tracker

**Feature Branch**: `041-gold-purchase-tab`

**Created**: 2026-12-20

**Status**: Draft

**Access-Control Classification**: **Protected (`Login Required: Yes`)** — Sub-tab inside the Finance Status Tracker (`/finance-status`); UI requires an active authenticated browser session (`@login_required`), and all backend API endpoints (`/api/v1/gold-purchase/*`) enforce `@finance_auth_required` (session + CSRF or `FINANCE_API_TOKEN` Bearer auth).

**Input**: User description: "Feature: Add a Gold Purchase Tab to the Finance Status Tracker..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Gold Purchase Tab Navigation & Secured Access (Priority: P1)

An authenticated user opens the Finance Status Tracker (`/finance-status`) and sees a new **Gold Purchase** tab positioned immediately after the **Summary** tab, matching the existing Light/Dark Mode theme and security standards.

**Why this priority**: Establishes the tab entry point and ensures sensitive personal gold purchase records are protected under the same authentication and CSRF controls as the rest of Finance Status Tracker.

**Independent Test**: Open `/finance-status` while logged out (verify redirect to `/login?next=/finance-status`), sign in, verify the **Gold Purchase** tab button appears immediately after **Summary**, and confirm unauthenticated requests to Gold Purchase APIs return HTTP `401` JSON.

**Acceptance Scenarios**:

1. **Given** an authenticated user on `/finance-status`, **When** they view the tab bar, **Then** **Gold Purchase** appears immediately after **Summary** (before **Finance Summary Updater**, **Config Mapping**, and **Prompts**).
2. **Given** an unauthenticated request to any Gold Purchase API endpoint, **When** evaluated without a valid session or Bearer token, **Then** the server returns HTTP `401` JSON (`{"error": "Authentication required"}`), and mutating browser-session requests without a valid CSRF token fail with HTTP `400`.

---

### User Story 2 - Scheme Summary Section with Inline Editing (Priority: P1)

Within the **Gold Purchase** tab, the user views a **Scheme Summary** card/table displaying `Scheme ID` (String), `Store Location` (String), `Scheme Code` (String), and `Start Date` (Date), and can click a single compact **Edit** button for the entire section to toggle inline editing with **Save** and **Cancel** actions.

**Why this priority**: Captures the gold savings scheme metadata in one clean header block with low-friction inline editing.

**Independent Test**: View the Scheme Summary card, click the single **Edit** button, modify `Scheme ID`, `Store Location`, `Scheme Code`, and `Start Date`, click **Save** (confirming via the confirmation popup), reload the page, and verify persisted values are displayed; also test **Cancel** discards unsaved edits.

**Acceptance Scenarios**:

1. **Given** the user is on the **Gold Purchase** tab, **When** the Scheme Summary section renders, **Then** it displays `Scheme ID`, `Store Location`, `Scheme Code`, and `Start Date` in read-only mode with a single compact **Edit** button.
2. **Given** the user clicks **Edit**, **When** inline editing activates, **Then** all four fields become editable inputs accompanied by **Save** and **Cancel** buttons.
3. **Given** the user edits fields and clicks **Save** (and confirms in the confirmation popup), **When** saved, **Then** the updated scheme details persist and return to read-only display; clicking **Cancel** restores the previous values without saving.

---

### User Story 3 - Gold Purchase Details Table with Full CRUD & Weight Auto-Calculation (Priority: P1)

Below the Scheme Summary, the user manages a **Gold Purchase Details** table supporting Add, Update, and Delete operations across sequential `#`, `Purchase Date`, `Purchase Amount`, `Purchase Mode` (`CASH`, `CREDIT CARD`, `UPI-PhonePe`, `UPI-Google Pay`), `Gold Rate (Per Gram)`, `Weight (g)` (auto-calculated from `Purchase Amount / Gold Rate` or manually editable), and `Payment Status` (`Confirmed`, `Pending`, `In-Progress` badge/dropdown).

**Why this priority**: Tracking every monthly/ad-hoc gold purchase with automatic gram calculation and payment status is the core business value of this tab.

**Independent Test**: Add a purchase entry (entering `Purchase Amount` and `Gold Rate` and verifying `Weight (g)` auto-calculates, plus testing manual weight override), confirm via popup, verify sequential `#` numbering and status badge rendering, edit the entry, and delete it (confirming via popup).

**Acceptance Scenarios**:

1. **Given** the user enters `Purchase Amount` and `Gold Rate (Per Gram)` in the Add/Edit form, **When** `Gold Rate > 0` and the user has not manually overridden weight, **Then** `Weight (g)` automatically computes `Purchase Amount / Gold Rate` (formatted to 4 decimal places), while remaining manually editable.
2. **Given** the user submits a new purchase entry with valid fields and confirms in the confirmation popup, **When** saved, **Then** it appears in the table with sequential `#` numbering, formatted currency/weight values, and a styled `Payment Status` badge (`Confirmed`, `Pending`, or `In-Progress`).
3. **Given** an existing row in the Gold Purchase Details table, **When** the user clicks **Edit** (or **Delete**) and confirms in the confirmation popup, **Then** the row updates (or is removed and remaining rows re-number sequentially).

---

### Edge Cases

- What happens if `Gold Rate (Per Gram)` is `0` or empty? Auto-calculation does not divide by zero; `Weight (g)` remains blank or preserves manual input, and validation rejects non-positive rates/amounts on submit.
- What happens if the user manually edits `Weight (g)` after entering amount and rate? Manual weight is preserved on submit rather than overwritten.
- What happens if `Scheme Summary` has not been saved yet on a fresh database? Empty/default placeholders (`--`) are shown until the user saves initial values.
- What happens when toggling Light Mode / Dark Mode or printing? All cards, inputs, badges, and tables adapt to the active theme and print cleanly.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Finance Status Tracker (`/finance-status`) MUST include a **Gold Purchase** tab positioned immediately after the **Summary** tab, matching existing UI styling and Light/Dark Mode.
- **FR-002**: All Gold Purchase UI views and `/api/v1/gold-purchase/*` endpoints MUST enforce the same authentication and authorization standards as existing Finance Status Tracker views (`@login_required`) and APIs (`@finance_auth_required` supporting browser session + CSRF or `FINANCE_API_TOKEN` Bearer auth).
- **FR-003**: The **Scheme Summary** section MUST display `Scheme ID` (String), `Store Location` (String), `Scheme Code` (String), and `Start Date` (Date), with a single compact **Edit** button toggling inline editing with **Save** and **Cancel** actions.
- **FR-004**: The **Gold Purchase Details** table MUST support full CRUD (Add, Update, Delete) with columns: `#` (sequential row number), `Purchase Date` (Date), `Purchase Amount` (numeric currency), `Purchase Mode` (`CASH`, `CREDIT CARD`, `UPI-PhonePe`, `UPI-Google Pay`), `Gold Rate (Per Gram)` (numeric currency), `Weight (g)` (numeric, auto-calculated as `Purchase Amount / Gold Rate` when rate > 0 unless manually edited), and `Payment Status` (`Confirmed`, `Pending`, `In-Progress` badge/dropdown).
- **FR-005**: Every data-modifying button click (Scheme Summary **Save**, Purchase **Add**, **Save/Update**, and **Delete**) MUST display a **Confirm / Cancel** confirmation popup before executing the mutation.
- **FR-006**: All new `/api/v1/gold-purchase/*` endpoints MUST be documented in `docs/api.md` with HTTP method, `/api/v1/` path, `Secured` access tier, and usage locations.

### Key Entities

- **Gold Scheme Summary**: Single persisted scheme configuration (`scheme_id`, `store_location`, `scheme_code`, `start_date`, timestamps).
- **Gold Purchase Entry**: Persisted purchase record (`id`, `purchase_date`, `purchase_amount`, `purchase_mode`, `gold_rate`, `weight_grams`, `payment_status`, timestamps).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The **Gold Purchase** tab appears immediately after **Summary** in `/finance-status`, and 100% of unauthenticated `/api/v1/gold-purchase/*` requests return HTTP `401` JSON.
- **SC-002**: Users can view and inline-edit all 4 **Scheme Summary** fields (`Scheme ID`, `Store Location`, `Scheme Code`, `Start Date`) with a single **Edit** toggle and **Save**/**Cancel** controls.
- **SC-003**: Users can create, read, update, and delete **Gold Purchase Details** entries with all 7 required columns, accurate `Amount / Rate` weight auto-calculation, manual weight override, and confirmation popups on every mutation.
- **SC-004**: 100% of new `/api/v1/gold-purchase/*` endpoints are documented in `docs/api.md` as `Secured`.

## Assumptions

- Data is persisted in PostgreSQL alongside the existing Finance Status Tracker tables (`financial_status`, `prompts`), following the same lazy schema initialization pattern (`CREATE TABLE IF NOT EXISTS ...`) and `503 Service Unavailable` fallback when DB is unconfigured.
- Because the user requested a single Scheme Summary section for the Gold Purchase tab, a single active scheme row (e.g., `id = 1` upserted on save) models the Scheme Summary cleanly without multi-scheme complexity.
