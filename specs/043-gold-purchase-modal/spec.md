# Feature Specification: Gold Purchase Modal & Auto-Calculated Weight

**Feature Branch**: `043-gold-purchase-modal`

**Created**: 2026-12-20

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker UI and `/api/v1/finance/*` endpoints; inherits existing session + CSRF and Bearer token protections)

**Input**: User description: "Enhance the Gold Purchase tab of the Finance Status Tracker in the Patoli MotoHub Flask application by moving the Add Gold Purchase form into an interactive pop-up modal triggered by an "Add Gold Purchase" button, and by automatically calculating Weight (g) from the Purchase Amount and Gold Rate (Per Gram)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add Gold Purchase Modal Workflow (Priority: P1)

As a Finance Status Tracker user, I want the Gold Purchase tab to focus cleanly on the Scheme Summary and Gold Purchase Details history without an always-visible inline Add Gold Purchase form, and to open a responsive pop-up modal via an "Add Gold Purchase" button when I want to record a new purchase, so that the tab remains uncluttered on both desktop and mobile screens.

**Why this priority**: Moving the form into an on-demand modal immediately declutters the Gold Purchase tab and is the primary structural UX enhancement requested.

**Independent Test**: Open the Gold Purchase tab while logged in, verify no inline Add Gold Purchase form is visible on the page, click the "Add Gold Purchase" button in the tab header/action bar, verify the modal opens cleanly on desktop and mobile viewports, and verify dismissing via the Close ("X") button, Cancel button, Escape key, or backdrop click closes the modal and resets its fields.

**Acceptance Scenarios**:

1. **Given** an authenticated user is on the Gold Purchase tab, **When** viewing the tab before taking any action, **Then** no inline Add Gold Purchase form is displayed and a prominent "Add Gold Purchase" button is visible in the tab action bar.
2. **Given** the user clicks "Add Gold Purchase", **When** the modal opens, **Then** the Add Gold Purchase form is presented inside a responsive modal dialog matching the active Light/Dark theme on both desktop and mobile viewports.
3. **Given** the Add Gold Purchase modal is open with partially entered values, **When** the user clicks the Close ("X") button, clicks the Cancel button, presses the Escape key, or clicks the modal backdrop, **Then** the modal closes and resets all form fields and the weight preview.
4. **Given** the user submits a valid gold purchase inside the modal (and confirms via the confirmation dialog), **When** the save succeeds, **Then** the modal closes automatically, resets its fields, displays a success banner on the Gold Purchase tab, and refreshes the Gold Purchase summary metrics and history table without a full page reload.

---

### User Story 2 - Live Auto-Calculated Weight Inside the Modal (Priority: P1)

As a Finance Status Tracker user entering a gold purchase in the modal, I want the manual Weight (g) input field removed and replaced with a live read-only Weight (g) preview calculated from Purchase Amount divided by Gold Rate (Per Gram), so that I never have to compute or manually type gram weights.

**Why this priority**: Eliminates manual entry errors and division-by-zero risks in the modal form.

**Independent Test**: Open the Add Gold Purchase modal, verify no editable Weight (g) input exists, enter positive numbers into Purchase Amount and Gold Rate (Per Gram), confirm the read-only Weight (g) preview updates live to 4 decimal places (e.g., `2.0000 g`), and confirm zero or negative inputs are rejected with a clear validation message before submission.

**Acceptance Scenarios**:

1. **Given** the Add Gold Purchase modal is open, **When** inspecting the form fields, **Then** no editable Weight (g) input field exists, and a read-only calculated Weight (g) preview is shown.
2. **Given** the user enters a positive Purchase Amount (e.g., `15000`) and a positive Gold Rate (Per Gram) (e.g., `7500`), **When** either value changes, **Then** the Weight (g) preview updates live to `2.0000 g`.
3. **Given** either Purchase Amount or Gold Rate (Per Gram) is empty, zero, negative, or non-numeric, **When** previewing or attempting to submit, **Then** the preview displays `0.0000 g` without `NaN`/`Infinity`, and submission is blocked with a clear validation error message.

---

### User Story 3 - Authoritative Server-Side Calculation, Validation & Continuity (Priority: P1)

As a Finance Status Tracker user or API client creating or updating a gold purchase entry, I want the backend to validate that Purchase Amount and Gold Rate (Per Gram) are present, numeric, and strictly greater than zero, compute `weight_grams = round(purchase_amount / gold_rate_per_gram, 4)` authoritatively on the server, and persist it in PostgreSQL, so that all tables, totals, inline edits, and security checks remain accurate and protected.

**Why this priority**: Authoritative backend validation and calculation guarantee data integrity for both modal submissions and direct API calls.

**Independent Test**: Submit `POST` and `PUT` requests to `/api/v1/finance/gold-purchase/entries` without a weight field (and with a tampered weight field), verify the server computes and persists `round(purchase_amount / gold_rate_per_gram, 4)`, verify invalid/zero/negative inputs return HTTP 400 JSON, and verify existing totals and authentication/CSRF protections continue working.

**Acceptance Scenarios**:

1. **Given** a valid create or update request with `purchaseAmount > 0` and `goldRate > 0` (without `weightGrams`), **When** the backend processes it, **Then** it computes `weight_grams = round(purchase_amount / gold_rate_per_gram, 4)`, persists it to PostgreSQL, and returns the saved entry JSON.
2. **Given** a create or update request with missing, non-numeric, zero, or negative `purchaseAmount` or `goldRate`, **When** validated on the backend, **Then** the endpoint returns HTTP 400 JSON with a clear validation error message and never divides by zero.
3. **Given** an unauthenticated request or a browser session mutation missing `X-CSRFToken`, **When** calling `/api/v1/finance/gold-purchase/entries`, **Then** existing HTTP 401 / HTTP 400 security rejections remain enforced.

### Edge Cases

- What happens when `goldRate` is `0`, negative, or non-numeric? Frontend validation blocks submission with an error message, and backend validation returns HTTP 400 JSON without division by zero.
- What happens if an API caller sends a `weightGrams` value in the payload? The server ignores any client-supplied weight and authoritatively computes `round(purchase_amount / gold_rate_per_gram, 4)`.
- What happens when the user opens the modal, types values, closes it via Backdrop/Escape/Cancel/X, and re-opens it? All inputs and the Weight (g) preview are cleanly reset.
- What happens when inline row editing is used in the Gold Purchase Details table? The Weight (g) cell updates its preview read-only while editing Amount or Rate, and `PUT` omits `weightGrams` so the server recalculates it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Gold Purchase tab MUST remove the always-visible inline Add Gold Purchase form section and display an "Add Gold Purchase" button in the tab header/action bar.
- **FR-002**: Clicking "Add Gold Purchase" MUST open a responsive pop-up modal dialog containing the Add Gold Purchase form, styled consistently with the Finance Status Tracker Light/Dark theme on desktop and mobile viewports.
- **FR-003**: The Add Gold Purchase modal MUST support dismissal via a Close ("X") button, a Cancel button, pressing the Escape key, or clicking the backdrop, and MUST reset form fields on close and after successful submission.
- **FR-004**: Upon successful submission (after the existing confirmation dialog), the modal MUST close automatically, display a confirmation/success banner on the Gold Purchase tab, and refresh the Gold Purchase summary metrics and history table without a full page reload.
- **FR-005**: The Add Gold Purchase modal form MUST NOT contain an editable Weight (g) input field and MUST display a real-time read-only Weight (g) preview computed as `Purchase Amount / Gold Rate (Per Gram)` formatted to 4 decimal places (e.g., `0.0000 g`), falling back to `0.0000 g` for empty or invalid inputs.
- **FR-006**: The frontend MUST validate that `Purchase Amount > 0` and `Gold Rate (Per Gram) > 0` before submitting, preventing division by zero and showing a clear validation error message on invalid inputs.
- **FR-007**: The frontend `fetch()` payload sent to `/api/v1/finance/gold-purchase/entries` MUST omit any user-entered weight field while preserving session credentials and the `X-CSRFToken` header.
- **FR-008**: Backend creation (`POST`) and update (`PUT`) endpoints under `/api/v1/finance/gold-purchase/entries` MUST validate that `purchaseAmount` and `goldRate` are present, numeric, and strictly `> 0` (returning HTTP 400 JSON otherwise), and MUST authoritatively compute and persist `weight_grams = round(purchase_amount / gold_rate_per_gram, 4)` in PostgreSQL.

### Key Entities *(include if feature involves data)*

- **Gold Purchase Entry**: Individual gold purchase record with purchase date, `purchaseAmount` (`> 0`), purchase mode, `goldRate` (`> 0`), server-computed `weightGrams` (`round(purchaseAmount / goldRate, 4)`), and payment status.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The Gold Purchase tab renders zero inline Add Gold Purchase form sections and provides a working "Add Gold Purchase" modal trigger accessible on desktop and mobile screens.
- **SC-002**: 100% of modal dismissal paths (Close "X", Cancel, Escape, backdrop click, and post-save close) close the dialog and reset form state cleanly.
- **SC-003**: 100% of created and updated Gold Purchase entries store `weight_grams = round(purchase_amount / gold_rate_per_gram, 4)` without manual weight entry.
- **SC-004**: 100% of zero, negative, missing, or non-numeric `Purchase Amount` or `Gold Rate (Per Gram)` submissions are rejected cleanly with clear validation errors and zero division-by-zero exceptions.

## Assumptions

- Formatting the live Weight (g) preview to 4 decimal places (`0.0000 g`) matches the server-side `round(..., 4)` persistence precision and the Gold Purchase Details table display.
- Inline row editing in the Gold Purchase Details table also keeps Weight (g) read-only and lets the backend recalculate `weight_grams` on `PUT`.
- No database schema migration is required since `weight_grams NUMERIC(12, 4)` already exists in PostgreSQL.
