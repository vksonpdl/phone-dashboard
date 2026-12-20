# Feature Specification: Config Mapping & Summary Updater Creation Modals

**Feature Branch**: `044-finance-creation-modals`

**Created**: 2026-12-20

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker UI and `/api/v1/finance/*` endpoints; inherits existing session + CSRF and Bearer token protections)

**Input**: User description: "Refactor two inline creation forms in the Finance Status Tracker of the Patoli MotoHub Flask application—specifically the \"Add Asset Class / Type (One-to-Many)\" form on the Config Mapping tab and the \"Add New Record\" form on the Finance Summary Updater tab—into interactive pop-up modals triggered by action buttons, matching the UX pattern established for the Add Gold Purchase modal."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Config Mapping "Add Asset Class / Type" Modal (Priority: P1)

As a Finance Status Tracker user managing fund-to-asset mappings on the Config Mapping tab, I want the inline "Add Asset Class / Type (One-to-Many)" form removed from the main tab view and moved into an interactive pop-up modal opened by an "Add Asset Class / Type" button, so the Config Mapping tab focuses cleanly on existing mappings while still letting me create new one-to-many mappings on demand.

**Why this priority**: Declutters the Config Mapping tab and aligns its creation workflow with the Add Gold Purchase modal pattern.

**Independent Test**: Open the Config Mapping tab while logged in, verify no inline "Add Asset Class / Type (One-to-Many)" form is visible, click "Add Asset Class / Type", verify the modal opens with all existing inputs and fund-type checkboxes, submit a valid mapping (and confirm via confirmation dialog), and verify the modal closes, displays a success banner, and refreshes the mappings table without a page reload.

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the Config Mapping tab, **When** viewing the initial tab layout, **Then** no always-visible inline creation form is shown and an "Add Asset Class / Type" button is displayed in the tab action bar.
2. **Given** the user clicks "Add Asset Class / Type", **When** the modal opens, **Then** all existing one-to-many form inputs (Asset Class / Type name and Type of Fund checkboxes) are presented inside a responsive modal matching the Light/Dark theme.
3. **Given** the user submits a valid mapping inside the modal (with valid session auth and `X-CSRFToken`), **When** the `/api/v1/finance/*` request succeeds, **Then** the modal closes automatically, resets its fields, displays a confirmation banner on the Config Mapping tab, and refreshes the mappings table dynamically.

---

### User Story 2 - Finance Summary Updater "Add New Record" Modal (Priority: P1)

As a Finance Status Tracker user managing monthly records on the Finance Summary Updater tab, I want the inline "Add New Record" form removed from the main tab view and moved into an interactive pop-up modal opened by an "Add New Record" button, so the tab displays summary records cleanly without permanent form clutter.

**Why this priority**: Declutters the Finance Summary Updater tab on desktop and mobile while preserving the complete record creation workflow.

**Independent Test**: Open the Finance Summary Updater tab while logged in, verify no inline "Add New Record" form is visible, click "Add New Record", verify the modal opens with all existing record fields, submit a valid record, and verify the modal closes, displays a success banner, and refreshes the summary records without a full page reload.

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the Finance Summary Updater tab, **When** viewing the initial tab layout, **Then** no always-visible inline "Add New Record" form is shown and an "Add New Record" button is displayed in the tab action bar.
2. **Given** the user clicks "Add New Record", **When** the modal opens, **Then** all existing record fields (Year-Month, Type of Fund, Asset Class / Type, Current Status) and client-side validation are presented inside a responsive modal matching the Light/Dark theme.
3. **Given** the user submits a valid record inside the modal (with valid session auth and `X-CSRFToken`), **When** the `/api/v1/finance/*` request succeeds, **Then** the modal closes automatically, resets its fields, displays a confirmation banner on the Finance Summary Updater tab, and refreshes the summary records and totals dynamically.

---

### User Story 3 - Shared Modal Dismissal, Reset & Banner Safety (Priority: P1)

As a Finance Status Tracker user, I want both new creation modals to share the exact same dismissal, form-reset, confirmation-layering, and banner-handling behavior as the Add Gold Purchase modal across desktop and mobile viewports, so the entire Finance Status Tracker feels cohesive and error-free.

**Why this priority**: Guarantees consistent UX, accessibility, and zero runtime errors (`clearBanner` / modal layering) across all tabs.

**Independent Test**: Open each modal, enter partial data or trigger a validation error banner, dismiss via Close ("X"), Cancel, Escape key, or backdrop click, reopen the modal, and confirm all inputs and modal error banners were cleanly reset without JavaScript errors.

**Acceptance Scenarios**:

1. **Given** either creation modal is open with entered values or a validation banner, **When** the user clicks Close ("X"), clicks Cancel, presses Escape (when the confirmation dialog is not open), or clicks the modal backdrop, **Then** the modal closes and resets all inputs and modal banners.
2. **Given** a user submits a valid form inside either modal, **When** the confirmation dialog opens, **Then** the confirmation dialog renders cleanly above the creation modal, and cancelling confirmation leaves the creation modal open with the user's entered values intact.

### Edge Cases

- What happens when `Escape` is pressed while the confirmation modal is open on top of either creation modal? The creation modal remains open until the confirmation modal is resolved, preventing accidental loss of form state.
- What happens when validation fails inside either modal (e.g., empty Asset Class name, no Fund Type selected, or non-integer Current Status)? An error banner is displayed inside the modal via `setBanner(...)` / cleared via `clearBanner(...)` without throwing any `ReferenceError`.
- What happens on mobile viewports? Both modals scroll vertically within `calc(100vh - 32px)` if needed and stack form fields cleanly without horizontal overflow.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Config Mapping tab MUST remove the always-visible inline "Add Asset Class / Type (One-to-Many)" form section and display an "Add Asset Class / Type" button in the tab action bar.
- **FR-002**: Clicking "Add Asset Class / Type" MUST open a responsive pop-up modal containing the complete "Add Asset Class / Type (One-to-Many)" form, preserving all existing inputs, one-to-many fund type selection controls, client-side validation, confirmation prompt, session auth, `X-CSRFToken`, and `/api/v1/finance/...` payload.
- **FR-003**: Upon successful Config Mapping creation, the modal MUST close automatically, reset its form state, show a success banner on the Config Mapping tab, and refresh the mappings table dynamically.
- **FR-004**: The Finance Summary Updater tab MUST remove the always-visible inline "Add New Record" form section and display an "Add New Record" button in the tab action bar.
- **FR-005**: Clicking "Add New Record" MUST open a responsive pop-up modal containing the complete "Add New Record" form, preserving all existing record fields, client-side validation, confirmation prompt, session auth, `X-CSRFToken`, and `/api/v1/finance/...` payload.
- **FR-006**: Upon successful record creation, the modal MUST close automatically, reset its form state, show a success banner on the Finance Summary Updater tab, and refresh the summary records and totals dynamically.
- **FR-007**: Both modals MUST support dismissal via Close ("X"), Cancel, Escape key, and backdrop click, MUST reset form fields and modal banners on close/cancel/success, and MUST use `setBanner` / `clearBanner` safely across desktop and mobile viewports in both Light and Dark themes.

### Key Entities *(include if feature involves data)*

- **Asset Class Mapping**: Existing one-to-many mapping entity (`assetClass`, `fundTypes[]`) managed via `/api/v1/finance/...`.
- **Financial Status Record**: Existing monthly summary record entity (`period`, `fundType`, `assetClass`, `currentStatus`) managed via `/api/v1/finance/...`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Neither the Config Mapping tab nor the Finance Summary Updater tab renders an always-visible inline creation form on initial load.
- **SC-002**: 100% of modal open, dismiss (Close "X", Cancel, Escape, backdrop click), reset, and post-submit refresh flows operate cleanly on desktop and mobile viewports with zero console/banner errors.
- **SC-003**: 100% of existing Config Mapping and Finance Summary Updater validation, confirmation dialog, CSRF, and `/api/v1/finance/*` API contracts continue passing without regression.

## Assumptions

- Existing backend endpoints under `/api/v1/finance/*` require no backend changes since payloads, authentication, and validation remain unchanged.
- Existing `setBanner` and `clearBanner` helpers in `static/finance-status.js` are reused for modal-level and tab-level banners.
