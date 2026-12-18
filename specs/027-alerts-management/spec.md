# Feature Specification: Alerts Management

**Feature Branch**: `027-alerts-management`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Introduce an Alerts functionality across the database, backend API, and UI: Database Table (alerts): Create a new PostgreSQL table named alerts (id, alert_type constrained to INFO/WARN/ERROR, alert_message supporting long multi-line messages, created_at defaulting to CURRENT_TIMESTAMP). REST API Endpoints: Expose GET /api/alerts (server-side pagination and sorting by alert_type, created_at, alert_message; default created_at desc), POST /api/alerts, DELETE /api/alerts/<id>, DELETE /api/alerts using existing auth middleware supporting both Google OAuth session and X-API-Key header. New 'Alerts' Tab under Patoli MotoHub Dashboard matching existing UI style and Dark/Light mode toggle, with 3 columns (Alert Type, Created At, Message), interactive column sorting with visual indicator resetting to page 1, pagination controls (Previous/Next, Page X of Y, total count, selectable page size resetting to page 1, disabled Previous on page 1 and Next on last page), visually distinct INFO/WARN/ERROR badges, preserved newlines for long messages, clean empty state, Delete row button and Clear All button (disabled when empty) with confirmation popups."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View, Sort, and Paginate Alerts in Patoli MotoHub Dashboard (Priority: P1)

An authorized user opens the **Patoli MotoHub** dashboard and navigates to the new **Alerts** tab to review system/application alerts ordered newest-first, scan severity levels quickly via distinct visual badges (`INFO`, `WARN`, `ERROR`), read multi-line alert messages cleanly, sort by any column, and page through large alert histories.

**Why this priority**: Viewing, sorting, and paging through recorded alerts is the primary user workflow of the Alerts feature.

**Independent Test**: Can be tested by populating sample `INFO`, `WARN`, and `ERROR` alerts (including multi-line messages), opening the **Alerts** tab, verifying default descending `Created At` order, toggling column sorts (confirming reset to page 1 and sort indicator updates), changing page size and navigating pages, and verifying Dark/Light mode styling and empty-state rendering.

**Acceptance Scenarios**:

1. **Given** an authorized user opens the **Alerts** tab and alerts exist, **When** the tab loads, **Then** alerts are displayed in a table with columns **Alert Type**, **Created At**, and **Message**, sorted newest-first (`Created At` descending), with visually distinct `INFO`, `WARN`, and `ERROR` badges and preserved newlines for long multi-line messages.
2. **Given** alerts are displayed, **When** the user clicks any column header (**Alert Type**, **Created At**, or **Message**), **Then** the sort order toggles between ascending and descending, a clear sort indicator appears on the active column, and the view resets to page 1.
3. **Given** multiple pages of alerts exist, **When** the user changes the page size (e.g., `10`, `25`, `50`), **Then** the view resets to page 1 and displays the updated page count and total alerts count, with **Previous** disabled on page 1 and **Next** disabled on the last page.
4. **Given** no alerts exist, **When** the **Alerts** tab loads, **Then** a clean empty-state message (e.g., `"No alerts found"`) is displayed and **Clear All** is disabled.

---

### User Story 2 - Create and Retrieve Alerts via Authenticated Service Interface (Priority: P2)

Authorized users and automated integrations (using either an authenticated web session or an API key header) can record new `INFO`, `WARN`, or `ERROR` alerts and retrieve paginated, sorted alert lists.

**Why this priority**: Enables both automated services and dashboard workflows to record and query alerts securely.

**Independent Test**: Can be tested by submitting valid and invalid alert creation requests (with session or API key authentication) and verifying validation errors for invalid `alert_type` or empty `alert_message`, as well as server-side sorting and pagination metadata on retrieval.

**Acceptance Scenarios**:

1. **Given** an authenticated caller (via web session or API key), **When** they submit a new alert with a valid `alert_type` (`INFO`, `WARN`, or `ERROR`) and non-empty `alert_message`, **Then** the alert is persisted with a creation timestamp and returned with success status.
2. **Given** an authenticated caller submits an invalid `alert_type` (not `INFO`, `WARN`, or `ERROR`) or an empty/whitespace `alert_message`, **When** validation runs, **Then** the request is rejected with a clear validation error and no record is stored.
3. **Given** an unauthenticated caller (neither valid session nor valid API key), **When** they call any alert endpoint, **Then** access is denied.

---

### User Story 3 - Delete Individual Alerts and Clear All Alerts with Confirmation (Priority: P3)

An authorized user managing the **Alerts** tab can delete an individual alert or clear all alerts at once, with a mandatory confirmation popup before any deletion executes.

**Why this priority**: Keeps the alert log tidy while preventing accidental data loss per project governance (Mandatory Confirmation for Data-Modifying UI Actions).

**Independent Test**: Can be tested by clicking **Delete** on an alert row and **Clear All** at the top of the tab, verifying that cancelling the confirmation popup leaves data unchanged and confirming executes the deletion and refreshes the table/pagination state.

**Acceptance Scenarios**:

1. **Given** alerts exist on the **Alerts** tab, **When** the user clicks **Delete** on a row, **Then** a confirmation popup appears with **Confirm** and **Cancel** buttons; clicking **Confirm** deletes that alert and refreshes the list, while clicking **Cancel** closes the popup with no changes.
2. **Given** alerts exist on the **Alerts** tab, **When** the user clicks **Clear All**, **Then** a confirmation popup appears with **Confirm** and **Cancel** buttons; clicking **Confirm** removes all alerts, shows the empty state, and disables **Clear All**.
3. **Given** an attempt to delete a non-existent alert identifier, **When** the request is processed, **Then** a clear not-found error response is returned.

---

### Edge Cases

- **Long Multi-Line Messages**: Alert messages containing newlines, indentation, or long text wrap cleanly without breaking table layout.
- **Last Item on a Page Deleted**: Deleting the only alert on page > 1 adjusts pagination cleanly (e.g., moves back to the previous valid page or shows empty state if none remain) rather than stranding the user on an empty page.
- **Invalid Query Parameters**: Invalid `sort_by`, `sort_order`, `page`, or `page_size` values are rejected or normalized safely without exposing server errors.
- **Theme Consistency**: All badges, table rows, pagination controls, empty states, and confirmation popups respect the Dark Mode / Light Mode toggle.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST persist alerts with a unique auto-incrementing identifier (`id`), severity (`alert_type` constrained to `INFO`, `WARN`, `ERROR`), non-empty multi-line message (`alert_message`), and creation timestamp (`created_at`, defaulting to current timestamp).
- **FR-002**: System MUST expose authenticated endpoints (supporting both user web sessions and API key header authentication) to list alerts with server-side pagination and sorting, create alerts, delete a single alert by ID, and clear all alerts.
- **FR-003**: Alert listing MUST default to descending `created_at` (newest first), support sorting by `alert_type`, `created_at`, or `alert_message` (`asc`/`desc`), support `page` and `page_size` parameters, and return pagination metadata (`total_count`, `page`, `page_size`, `total_pages`) alongside the alert items.
- **FR-004**: Alert creation MUST validate that `alert_type` is `INFO`, `WARN`, or `ERROR` and `alert_message` is non-empty, rejecting invalid payloads with a clear error message.
- **FR-005**: Single-alert deletion MUST return a clear not-found error when the target alert ID does not exist.
- **FR-006**: The **Patoli MotoHub** dashboard MUST include a new **Alerts** tab matching existing styling and Dark Mode / Light Mode theming, displaying **Alert Type**, **Created At**, and **Message** columns with visually distinct `INFO`, `WARN`, and `ERROR` badges and preserved newlines for long messages.
- **FR-007**: Clicking any column header (**Alert Type**, **Created At**, **Message**) MUST toggle ascending/descending sort order, display an active sort indicator, and reset to page 1.
- **FR-008**: The **Alerts** tab MUST provide pagination controls (**Previous**, **Next**, `"Page X of Y"`, total alerts count, selectable page size e.g. `10`/`25`/`50` resetting to page 1), disabling **Previous** on page 1 and **Next** on the last page, and displaying a clean empty state (e.g., `"No alerts found"`) when empty.
- **FR-009**: Per project governance (Mandatory Confirmation for Data-Modifying UI Actions), clicking **Delete** on a row or **Clear All** (disabled when empty) MUST open a confirmation popup with **Confirm** and **Cancel** buttons before performing any deletion.

### Key Entities *(include if feature involves data)*

- **Alert**: Represents a recorded system/application notification with `id`, `alert_type` (`INFO` | `WARN` | `ERROR`), `alert_message` (multi-line text), and `created_at` (timestamp with time zone).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of valid alert creations, single deletions, clear-all actions, and paginated/sorted retrievals succeed under both session and API key authentication, while unauthenticated requests are rejected.
- **SC-002**: 100% of invalid alert payloads (unsupported `alert_type` or empty `alert_message`) and missing-ID deletions return clear client error responses without modifying stored alerts.
- **SC-003**: Users can view newest-first alerts, sort any of the 3 columns, switch page sizes, navigate pages, and delete/clear alerts with confirmation popups across both Light Mode and Dark Mode.

## Assumptions

- Alerts storage reuses the existing PostgreSQL connection configuration and lazy schema-initialization pattern used by other persisted features.
- Existing authentication middleware supporting Google OAuth web sessions and `X-API-Key` headers will protect all alert endpoints and UI access.
- Documentation (`docs/features.md`, `docs/api.md`, `docs/contributing.md`) will be updated alongside implementation per project governance.
