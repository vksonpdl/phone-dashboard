# Feature Specification: Gold Purchase Auto-Calculated Weight

**Feature Branch**: `042-gold-weight-auto-calc`

**Created**: 2026-12-20

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker UI and `/api/v1/finance/*` endpoints; inherits existing session + CSRF and Bearer token protections)

**Input**: User description: "Enhance the Add Gold Purchase form on the Gold Purchase tab of the Finance Status Tracker in the Patoli MotoHub Flask application by removing manual Weight (g) entry and automatically calculating weight from the Purchase Amount and Gold Rate (Per Gram)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Live Weight Preview Without Manual Entry (Priority: P1)

As a Finance Status Tracker user recording a gold purchase, I want to enter only the Purchase Amount and Gold Rate (Per Gram) and see the calculated Weight (g) update live in the Add Gold Purchase form without an editable Weight (g) input box, so that I cannot accidentally enter a mismatched weight.

**Why this priority**: Removing manual weight entry and showing a live calculated preview eliminates data-entry errors and is the core user-facing change requested.

**Independent Test**: Open the Gold Purchase tab while logged in, verify there is no editable Weight (g) input in the Add Gold Purchase form, type positive numbers into Purchase Amount and Gold Rate (Per Gram), and confirm the read-only Weight (g) preview updates immediately as `Purchase Amount / Gold Rate (Per Gram)` formatted to 4 decimal places (e.g., `0.0000 g`).

**Acceptance Scenarios**:

1. **Given** an authenticated user is on the Gold Purchase tab, **When** viewing the Add Gold Purchase form, **Then** no editable Weight (g) input field is shown, and a read-only calculated Weight (g) preview is displayed.
2. **Given** the user enters a positive Purchase Amount (e.g., `15000`) and a positive Gold Rate (Per Gram) (e.g., `7500`), **When** either field changes, **Then** the read-only Weight (g) preview updates live to display the quotient formatted to 4 decimal places (`2.0000 g`).
3. **Given** either Purchase Amount or Gold Rate (Per Gram) is empty, zero, negative, or non-numeric, **When** viewing the Add Gold Purchase form, **Then** the Weight (g) preview displays a neutral placeholder (such as `0.0000 g` or `--`) without producing `NaN` or `Infinity`.

---

### User Story 2 - Authoritative Server-Side Weight Calculation & Validation (Priority: P1)

As a Finance Status Tracker user or API client submitting a gold purchase (create or update), I want the server to validate that Purchase Amount and Gold Rate (Per Gram) are present, numeric, and strictly greater than zero, and compute and persist `weight_grams` authoritatively on the server, so that stored weights, history rows, and total gold weight summaries remain accurate and protected against division-by-zero or tampered payloads.

**Why this priority**: Server-side calculation and strict validation guarantee data integrity across both the UI and direct API callers, preventing division-by-zero errors or inconsistent weight records.

**Independent Test**: Submit a new gold purchase without a weight field in the request payload (and also test updating an existing purchase), verify the response and persisted record store `round(purchase_amount / gold_rate_per_gram, 4)`, and verify requests with zero, negative, missing, or non-numeric amount or rate are rejected with HTTP 400 JSON.

**Acceptance Scenarios**:

1. **Given** an authenticated user or API client submits a valid gold purchase with `purchase_amount > 0` and `gold_rate_per_gram > 0` (with no weight field required), **When** the create or update request is processed, **Then** the system computes `weight_grams = round(purchase_amount / gold_rate_per_gram, 4)`, persists it alongside the purchase amount and gold rate, and returns the saved entry with the computed weight.
2. **Given** a create or update request has a missing, non-numeric, zero, or negative `purchase_amount` or `gold_rate_per_gram`, **When** the request is validated, **Then** the system rejects it with HTTP 400 JSON and a clear validation error message without attempting division by zero.
3. **Given** the user submits the Add Gold Purchase form in the UI with invalid, zero, or negative Purchase Amount or Gold Rate (Per Gram), **When** clicking Add Purchase, **Then** frontend validation blocks submission and displays a clear validation error message.

---

### User Story 3 - Continuity of Gold Purchase History, Totals, and Security (Priority: P2)

As a Finance Status Tracker user, I want existing Gold Purchase history rows, inline row editing, total gold weight summaries, confirmation prompts, and authentication/CSRF protections to continue working seamlessly with the auto-calculated weight behavior.

**Why this priority**: Existing workflows, totals, and security boundaries must remain intact while adopting the auto-calculated weight rule.

**Independent Test**: Create a new purchase via the updated form, verify the Gold Purchase Details table and total weight summary update accurately, edit an existing row's amount or rate and confirm its stored weight recalculates on save, and verify unauthenticated or missing-CSRF requests remain rejected.

**Acceptance Scenarios**:

1. **Given** a new gold purchase is added from the Add Gold Purchase form, **When** the submission succeeds (after the standard confirmation dialog), **Then** the Gold Purchase Details table and total gold weight summary reflect the newly computed weight.
2. **Given** an unauthenticated request or a browser session write request missing a valid CSRF token is sent to the Gold Purchase endpoints, **When** the request arrives, **Then** existing HTTP 401 / HTTP 400 security rejections remain enforced.

### Edge Cases

- What happens when `gold_rate_per_gram` is `0` or `"0"` or negative? Both frontend validation and backend validation reject it with a clear message; division by zero never occurs.
- What happens when `purchase_amount / gold_rate_per_gram` yields a repeating decimal (e.g., `10000 / 7333`)? The live UI preview and persisted `weight_grams` round consistently to 4 decimal places (`1.3637`).
- What happens if an API caller still includes a `weightGrams` / `weight_grams` field in the JSON body? The server ignores any client-supplied weight and authoritatively computes `round(purchase_amount / gold_rate_per_gram, 4)`.
- What happens if `purchase_amount` or `gold_rate_per_gram` is omitted, `null`, empty string, or non-numeric? Backend validation returns HTTP 400 JSON with a clear error message.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Add Gold Purchase form on the Gold Purchase tab MUST remove the editable Weight (g) input field.
- **FR-002**: The Add Gold Purchase form MUST display a read-only calculated Weight (g) preview that dynamically updates as the user types valid positive numbers into Purchase Amount and Gold Rate (Per Gram), formatted to 4 decimal places (e.g., `0.0000 g`), and shows a safe placeholder when either input is missing or non-positive.
- **FR-003**: The Gold Purchase frontend MUST validate that Purchase Amount > 0 and Gold Rate (Per Gram) > 0 before submitting, displaying a clear error message and blocking submission if either value is missing, zero, negative, or non-numeric.
- **FR-004**: The Gold Purchase frontend submission payload to `/api/v1/finance/...` MUST NOT require a user-entered weight field and MUST continue sending session credentials and the `X-CSRFToken` header on mutating requests.
- **FR-005**: The Gold Purchase creation and update endpoints under `/api/v1/finance/...` MUST validate that `purchase_amount` and `gold_rate_per_gram` are present, numeric, and strictly greater than zero (`> 0`), returning HTTP 400 JSON with a clear error message when invalid.
- **FR-006**: The Gold Purchase creation and update endpoints MUST authoritatively compute `weight_grams = round(purchase_amount / gold_rate_per_gram, 4)` on the server and persist the computed value in the database alongside `purchase_amount` and `gold_rate_per_gram`.
- **FR-007**: Existing Gold Purchase history rows, total gold weight summaries, confirmation dialogs for data-modifying actions, and authentication/CSRF/Bearer-token protections MUST remain intact.

### Key Entities *(include if feature involves data)*

- **Gold Purchase Entry**: Represents an individual gold purchase record containing purchase date, purchase amount (`> 0`), purchase mode, gold rate per gram (`> 0`), server-computed weight in grams (`round(purchase_amount / gold_rate_per_gram, 4)`), and payment status.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of newly created or updated Gold Purchase records store a `weight_grams` value equal to `round(purchase_amount / gold_rate_per_gram, 4)` without requiring manual weight entry.
- **SC-002**: 100% of invalid create/update attempts with zero, negative, missing, or non-numeric Purchase Amount or Gold Rate (Per Gram) are rejected cleanly with a clear validation message and zero unhandled division-by-zero errors.
- **SC-003**: Users see the calculated Weight (g) preview update immediately upon entering valid Purchase Amount and Gold Rate (Per Gram) values in the Add Gold Purchase form.
- **SC-004**: All existing Gold Purchase summary totals, table displays, and authentication/CSRF checks continue to pass without regression.

## Assumptions

- Formatting the live Weight (g) preview to 4 decimal places (`0.0000 g`) aligns the UI preview directly with the server-side `round(..., 4)` persistence precision.
- Inline row editing in the Gold Purchase Details table (when updating an existing entry) will also have its `weight_grams` recalculated authoritatively by the backend PUT endpoint from the submitted `purchase_amount` and `gold_rate_per_gram`.
- No database schema migration is required because the existing `weight_grams` column already stores numeric gram weights.
