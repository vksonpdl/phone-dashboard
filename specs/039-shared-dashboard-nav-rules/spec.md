# Feature Specification: Shared Dashboard Navigation Bar & Governance Rules

**Feature Branch**: `039-shared-dashboard-nav-rules`

**Created**: 2026-12-19

**Status**: Draft

**Access-Control Classification**: UI navigation enhancement across existing **Public (`Login Required: No`)** Patoli MotoHub dashboard (`/`) and **Protected (`Login Required: Yes`)** Finance Status Tracker (`/finance-status`); no new endpoints or data models added.

**Input**: User description: "Add a shared top navigation bar across both the Patoli MotoHub dashboard and the Finance Status Tracker so users can switch seamlessly between them, and update the project constitution to enforce navigation and Telegram reporting rules whenever any new dashboard is added..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Shared Top Navigation Bar Across Dashboards (Priority: P1)

A user viewing either the Patoli MotoHub dashboard (`/`) or the Finance Status Tracker (`/finance-status`) sees a consistent, mobile-friendly top navigation bar with clear links to **Patoli MotoHub** (`/`) and **Finance Status Tracker** (`/finance-status`), with the active dashboard visually highlighted.

**Why this priority**: Operators frequently switch between server health monitoring and personal finance tracking; a shared navigation bar makes switching effortless on both desktop and mobile without typing URLs manually.

**Independent Test**: Load `/` without logging in (verify shared nav bar renders with **Patoli MotoHub** highlighted as active), click **Finance Status Tracker** while logged out (verify redirect to `/login?next=/finance-status`), sign in, verify `/finance-status` renders the shared nav bar with **Finance Status Tracker** highlighted as active alongside the **Logout** button, and click **Patoli MotoHub** to return to `/`.

**Acceptance Scenarios**:

1. **Given** a user visits `/` (public, no login required), **When** the page renders, **Then** the shared top navigation bar displays **Patoli MotoHub** (marked active) and **Finance Status Tracker** (`/finance-status`).
2. **Given** an unauthenticated user on `/`, **When** they click **Finance Status Tracker** in the shared navigation bar, **Then** they are redirected to `/login?next=/finance-status` and returned to `/finance-status` after signing in.
3. **Given** an authenticated user on `/finance-status`, **When** the page renders, **Then** the shared top navigation bar displays **Patoli MotoHub** (`/`) and **Finance Status Tracker** (marked active), while the **Logout** button remains accessible in the Finance header without cluttering the shared navigation bar.
4. **Given** a user switches between Dark Mode and Light Mode or views either dashboard on a mobile viewport, **When** the shared navigation bar renders, **Then** it adapts cleanly to the active theme and wraps/aligns without overlapping or clipping.

---

### User Story 2 - Constitution Rules for New Dashboards (Priority: P1)

The project constitution explicitly mandates two additional governance rules whenever any new dashboard, sub-dashboard, or top-level module is added: (1) inclusion in the shared top navigation bar across all dashboards, and (2) registration of the new dashboard's direct URL/route in the Telegram device info/status message.

**Why this priority**: Codifying these rules in the constitution ensures every future dashboard remains discoverable both in the web UI and from Telegram.

**Independent Test**: Inspect `.specify/memory/constitution.md` to confirm both rules are clearly documented alongside the existing Access-Control Classification Check.

**Acceptance Scenarios**:

1. **Given** a contributor reviews `.specify/memory/constitution.md`, **When** they check the governance rules for adding new dashboards, **Then** they find explicit mandatory requirements for (1) Shared Navigation Bar Inclusion across all existing and new dashboards, and (2) Telegram Device Info Message URL Registration (using the device's configured host/IP/Tailscale address and port).

---

### Edge Cases

- What happens when a user clicks the currently active dashboard link in the shared navigation bar? It navigates cleanly (or remains on the active dashboard) with no broken state or extra prompts.
- What happens on narrow mobile screens (< 480px) with the shared navigation bar? Navigation links wrap or stack cleanly with adequate touch targets and remain legible in both Dark Mode and Light Mode.
- What happens if an authenticated user on `/finance-status` clicks **Patoli MotoHub** (`/`)? They navigate immediately to `/` without losing their Finance session unless they explicitly click **Logout**.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Both the Patoli MotoHub dashboard (`/`) and the Finance Status Tracker (`/finance-status`) MUST render a consistent, lightweight, mobile-friendly shared top navigation bar.
- **FR-002**: The shared top navigation bar MUST include clear navigation links for **Patoli MotoHub** (`/`) and **Finance Status Tracker** (`/finance-status`) and visually highlight whichever dashboard is currently active.
- **FR-003**: The shared top navigation bar MUST preserve existing authentication behavior: `/` remains public without login, while clicking **Finance Status Tracker** (`/finance-status`) while logged out redirects to `/login?next=/finance-status`.
- **FR-004**: The Finance Status Tracker **Logout** button MUST remain accessible in the Finance header without cluttering the shared top navigation bar.
- **FR-005**: The shared top navigation bar MUST adapt cleanly to both Light Mode and Dark Mode and remain responsive on mobile screens.
- **FR-006**: The project constitution MUST be updated to enforce two mandatory rules alongside the existing Access-Control Classification Check whenever any new dashboard, sub-dashboard, or top-level module is added:
  - **Shared Navigation Bar Inclusion**: Any newly added dashboard must include the shared top navigation bar and be added as a navigation link across all existing dashboards so every dashboard can navigate directly to every other dashboard.
  - **Telegram Device Info Message URL Registration**: Any newly added dashboard must have its direct URL/route (using the device's configured host/Tailscale/IP address and port) added to the Telegram device info/status report message.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of active dashboards (`/` and `/finance-status`) display the shared top navigation bar with working bidirectional navigation links and an accurate active state indicator.
- **SC-002**: Unauthenticated navigation from `/` to `/finance-status` via the shared navigation bar redirects to `/login?next=/finance-status` and returns to `/finance-status` upon valid login.
- **SC-003**: The shared navigation bar renders cleanly on both desktop and mobile viewports and in both Light Mode and Dark Mode without overlap or clipping.
- **SC-004**: The project constitution explicitly documents both mandatory future-dashboard rules (Shared Navigation Bar Inclusion and Telegram Device Info URL Registration).

## Assumptions

- In this codebase, the Finance Status Tracker UI route is `/finance-status` (`modules/finance_status_ui.py`), which already matches the existing `/login?next=/finance-status` flow and the existing URL in Telegram `format_device_info()` (`http://<CurrentIP>:8080/finance-status`).
- Because `format_device_info()` in `modules/telegram_bot.py` already includes both `Device Monitor` (`http://<CurrentIP>:8080`) and `Finance Status Tracker` (`http://<CurrentIP>:8080/finance-status`), no changes to `modules/telegram_bot.py` are needed for existing dashboards; Rule #2 governs all future dashboards added after this change.
