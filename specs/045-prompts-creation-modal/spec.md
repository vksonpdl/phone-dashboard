# Feature Specification: Prompts Section Creation Modal

**Feature Branch**: `045-prompts-creation-modal`

**Created**: 2026-12-20

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker UI and `/api/v1/finance/*` endpoints; inherits existing session + CSRF and Bearer token protections)

**Input**: User description: "Refactor the Prompts section of the Finance Status Tracker in the Patoli MotoHub Flask application by replacing the always-visible inline \"Add New Prompt\" form with an interactive pop-up modal triggered by an \"Add New Prompt\" button, matching the modal UX pattern established across the other Finance Status Tracker tabs."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add New Prompt Modal Workflow (Priority: P1)

As a Finance Status Tracker user managing reusable prompts on the Prompts tab, I want the always-visible inline "Add New Prompt" form removed from the main Prompts view and moved into an interactive pop-up modal triggered by an "Add New Prompt" button, so the Prompts section focuses cleanly on saved prompts across desktop and mobile viewports.

**Why this priority**: Removing permanent inline form clutter and matching the modal UX pattern used across Gold Purchase, Summary Updater, and Config Mapping is the core goal.

**Independent Test**: Open the Prompts tab while logged in, verify no inline "Add New Prompt" form is visible on initial load, click "Add New Prompt" in the action bar, verify the modal opens with the prompt title and multi-line prompt content fields, submit a valid prompt (and confirm via confirmation dialog), and verify the modal closes, displays a confirmation banner, and refreshes the saved prompts list without a full page reload.

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the Prompts tab, **When** viewing the initial layout, **Then** no always-visible inline creation form is displayed and an "Add New Prompt" button is shown in the Prompts action bar.
2. **Given** the user clicks "Add New Prompt", **When** the modal opens, **Then** the Prompt Title and Prompt Content fields are rendered inside a responsive modal dialog matching the active Light/Dark theme on desktop and mobile screens.
3. **Given** the user enters a valid Prompt Title and Prompt Content and confirms submission, **When** the `/api/v1/finance/*` save succeeds, **Then** the modal closes automatically, resets its fields, displays a confirmation banner on the Prompts tab, and refreshes the saved prompts list dynamically.

---

### User Story 2 - Modal Dismissal, Reset & Banner Safety (Priority: P1)

As a Finance Status Tracker user, I want the Add New Prompt modal to support Close ("X"), Cancel, Escape key, and backdrop click dismissal, reset all fields and validation banners on close/cancel/success, and use safe banner helpers without errors.

**Why this priority**: Ensures consistent modal behavior, clean state resets, and reliable error feedback.

**Independent Test**: Open the Add New Prompt modal, enter text or trigger a validation error (empty title/content), dismiss via Close ("X"), Cancel, Escape, or backdrop click, reopen the modal, and confirm inputs and modal error banners are cleared.

**Acceptance Scenarios**:

1. **Given** the Add New Prompt modal is open with entered values or a validation error banner, **When** the user clicks Close ("X"), clicks Cancel, presses Escape (while the confirmation modal is not open), or clicks the backdrop, **Then** the modal closes and resets all form fields and modal banners.
2. **Given** validation or an API error occurs while submitting inside the modal, **When** the error is handled, **Then** an error banner is displayed inside the modal using `setBanner` / `clearBanner` safely without closing the modal or losing user input.

### Edge Cases

- What happens when Escape is pressed while the confirmation modal is open over the Add New Prompt modal? The Add New Prompt modal stays open until the confirmation dialog is resolved.
- What happens when Prompt Title or Prompt Content is blank or whitespace-only? Client-side validation blocks submission and displays an error banner inside the modal.
- What happens on mobile screens with a multi-line `<textarea>`? The modal scrolls vertically within `calc(100vh - 32px)` without horizontal overflow.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Prompts tab MUST remove the always-visible inline "Add New Prompt" form section and display an "Add New Prompt" button in the Prompts tab header/action bar.
- **FR-002**: Clicking "Add New Prompt" MUST open a responsive pop-up modal containing the "Add New Prompt" form (`Prompt Title`, `Prompt Content`), preserving all client-side validation, confirmation prompts, session auth, `X-CSRFToken` headers, and `/api/v1/finance/...` submission payloads.
- **FR-003**: The Add New Prompt modal MUST support dismissal via Close ("X"), Cancel, Escape key, and backdrop click, and MUST reset form fields and modal banners on close, cancel, and successful submission.
- **FR-004**: Upon successful prompt creation, the modal MUST close automatically, display a confirmation banner on the Prompts tab, and refresh the saved prompts list dynamically without a full page reload.
- **FR-005**: Banner updates and resets MUST use existing safe banner helpers (`setBanner` / `clearBanner`) without throwing runtime errors.

### Key Entities *(include if feature involves data)*

- **Saved Prompt**: Existing reusable prompt entity (`title`, `promptText`) managed via `/api/v1/finance/...`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The Prompts tab renders zero inline creation forms on initial load and displays an "Add New Prompt" modal trigger button.
- **SC-002**: 100% of modal open, dismiss (Close "X", Cancel, Escape, backdrop click), reset, and post-save refresh flows work cleanly across desktop and mobile viewports.
- **SC-003**: Existing Prompts validation, confirmation modal, session/CSRF protections, and `/api/v1/finance/*` contracts continue passing without regression.

## Assumptions

- Existing backend `/api/v1/prompts` (under `/api/v1/finance/*` routing) requires no backend changes.
- Existing `setupModalDialog`, `setBanner`, and `clearBanner` helpers in `static/finance-status.js` are reused directly.
