# Feature Specification: Finance Status Tracker Authentication & CSRF Protection

**Feature Branch**: `037-finance-auth-csrf`

**Created**: 2026-12-19

**Status**: Draft

**Access-Control Classification**: **Protected (Login Required: Yes)** for Finance Status Tracker UI and APIs; **Public (Login Required: No)** for Core Patoli MotoHub Dashboard and non-finance endpoints.

**Input**: User description: "Implement session-based authentication (Flask-Login) and CSRF protection (Flask-WTF) exclusively for the Finance Status Tracker module (both UI views and backend API endpoints) within the Patoli MotoHub Flask application, while keeping the rest of the dashboard completely accessible without login..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Public Access to Core Patoli MotoHub Dashboard (Priority: P1)

An operator opens the main Patoli MotoHub dashboard (`/`) to monitor system overview, torrents, Wi-Fi, Telegram Actions, and Triggered Alerts without being prompted to log in.

**Why this priority**: The primary monitoring dashboard must remain frictionless and immediately available on the local network without blocking operational visibility.

**Independent Test**: Without an authenticated session, open `/` and fetch non-finance endpoints (`/api/system`, `/api/wifi`, `/api/torrents`, `/api/alerts`, `/api/telegram/status`); confirm all load directly with HTTP 200 and no login redirect.

**Acceptance Scenarios**:

1. **Given** an unauthenticated user, **When** they visit `/`, **Then** the Patoli MotoHub dashboard loads immediately with all non-finance tabs and live metrics accessible.
2. **Given** an unauthenticated user, **When** non-finance API endpoints are requested or mutated as designed (e.g., `/api/alerts`), **Then** they are not blocked by the Finance login gate or Finance CSRF requirement.

---

### User Story 2 - Protected Finance Status Tracker UI & APIs with Login & CSRF (Priority: P1)

A user attempting to view or modify personal financial data in the Finance Status Tracker must authenticate via `/login` using configured credentials, and all Finance state-changing requests must carry a valid CSRF token.

**Why this priority**: Personal financial records and reusable prompts are sensitive data that must be protected against unauthorized access and cross-site request forgery.

**Independent Test**: Attempt to open `/finance-status` while logged out (verify redirect to `/login?next=/finance-status`), call Finance APIs while logged out (verify HTTP 401 JSON), sign in with valid credentials (verify redirect back to Finance Status Tracker), send a mutating Finance API request without a CSRF token (verify HTTP 400), and click Logout (verify return to `/` and re-locking of Finance routes).

**Acceptance Scenarios**:

1. **Given** an unauthenticated user, **When** they navigate to `/finance-status`, **Then** they are redirected to `/login?next=/finance-status` and, after submitting valid credentials, are returned directly to the Finance Status Tracker.
2. **Given** an unauthenticated request to any Finance Status Tracker API endpoint (`/api/v1/financial-status*`, `/api/v1/prompts*`), **When** the request arrives, **Then** the server returns HTTP `401 Unauthorized` with JSON `{"error": "Authentication required"}` instead of an HTML redirect.
3. **Given** an authenticated session, **When** a state-changing request (`POST`, `PUT`, `PATCH`, `DELETE`) is sent to a Finance API endpoint without a valid CSRF token header, **Then** the server rejects it with HTTP `400`.
4. **Given** an authenticated user inside the Finance Status Tracker, **When** they click the Logout button in the header, **Then** their session is invalidated, they are returned to the public Patoli MotoHub dashboard (`/`), and subsequent Finance UI/API requests are locked again.

---

### User Story 3 - Constitution Access-Control Classification Rule (Priority: P2)

The project constitution explicitly mandates an Access-Control Classification Check (`Login Required: Yes/No`) for every newly added dashboard, sub-dashboard, or module before implementation.

**Why this priority**: Establishing a clear governance rule prevents accidental exposure of sensitive personal modules or unnecessary login walls on read-only operational dashboards.

**Independent Test**: Inspect the project constitution to confirm it defines both **Public (No Login Required)** and **Protected (Login + CSRF Required)** tiers and requires future feature specifications for new dashboards/modules to declare `Login Required: Yes/No` upfront.

**Acceptance Scenarios**:

1. **Given** a contributor reviews the project constitution, **When** they read the access-control governance principle, **Then** it defines Public vs. Protected tiers and requires every new dashboard or module specification to declare `Login Required: Yes` or `Login Required: No` upfront.

---

### Edge Cases

- What happens when invalid credentials are submitted on `/login`? The user remains on `/login` with a clear error message, no session is created, and the `next` parameter is preserved safely (validating against open redirects).
- What happens when `FINANCE_USER`, `FINANCE_PASS_HASH`, or `SECRET_KEY` is missing or misconfigured? Authentication fails safely (denying login rather than falling back to hardcoded credentials) and logs/surfaces a clear configuration error.
- What happens when an authenticated user's session expires while viewing `/finance-status`? API calls return `401` JSON and the UI redirects to `/login?next=/finance-status`.
- How does `/login` behave on mobile screens? It renders cleanly with responsive sizing, matches the Patoli MotoHub dashboard aesthetic, and provides a link back to `/`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The project constitution MUST include a mandatory Access-Control Classification Check requiring every new dashboard, sub-dashboard, or module specification to evaluate and declare `Login Required: Yes` (Protected: login + CSRF required) or `Login Required: No` (Public: no login required) upfront.
- **FR-002**: The core Patoli MotoHub dashboard (`/`), its tabs (System Overview, Torrent Status, Wi-Fi Dashboard, Telegram Actions, Triggered Alerts), and all non-finance endpoints MUST remain publicly accessible without authentication.
- **FR-003**: Accessing any Finance Status Tracker UI route (`/finance-status`) without an active authenticated session MUST redirect to `/login` preserving the `?next=` target so the user returns directly to the Finance Status Tracker after login.
- **FR-004**: Accessing any Finance Status Tracker API endpoint (`/api/v1/financial-status*`, `/api/v1/prompts*`) without an active authenticated session MUST return HTTP `401 Unauthorized` with JSON `{"error": "Authentication required"}`.
- **FR-005**: All state-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) on authentication forms (`/login`, `/logout`) and Finance Status Tracker APIs MUST enforce CSRF validation, rejecting missing or invalid CSRF tokens with HTTP `400`; Finance frontend requests MUST include the CSRF token in the `X-CSRFToken` HTTP header.
- **FR-006**: The application MUST provide `/login` (`GET`, `POST`) and `/logout` (`POST`) routes, validating credentials against environment-configured `FINANCE_USER` and `FINANCE_PASS_HASH` (using secure password hash verification) with no hardcoded credentials or secret keys.
- **FR-007**: Session cookies MUST be configured with `HttpOnly` enabled, `SameSite=Lax`, and an environment-loaded `SECRET_KEY`.
- **FR-008**: The Finance Status Tracker header MUST include a **Logout** button that invalidates the active session via `POST /logout` (with CSRF protection) and returns the user to `/`.
- **FR-009**: The `/login` page MUST match the Patoli MotoHub dashboard visual aesthetic, render cleanly on mobile screens, and include a link back to `/`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of non-finance dashboard routes and endpoints load with HTTP 200 without authentication.
- **SC-002**: 100% of unauthenticated requests to Finance Status Tracker UI routes redirect to `/login` (with `next`), and 100% of unauthenticated requests to Finance API endpoints return HTTP `401` JSON.
- **SC-003**: 100% of mutating requests (`POST`, `PUT`, `PATCH`, `DELETE`) to Finance API endpoints without a valid `X-CSRFToken` header fail with HTTP `400`.
- **SC-004**: Signing out via the Finance Status Tracker header Logout button immediately invalidates the session, returns the user to `/`, and blocks subsequent Finance UI/API access until re-authenticated.
- **SC-005**: The project constitution explicitly documents the mandatory Access-Control Classification Check (`Login Required: Yes/No`).

## Assumptions

- In this codebase, the Finance Status Tracker is served as a dedicated SPA at `/finance-status` backed by `/api/v1/financial-status*` and `/api/v1/prompts*`; both UI and all of those backend endpoints are protected as part of the Finance Status Tracker module.
- `Flask-Login` and `Flask-WTF` (with `Werkzeug` password hashing already present via Flask) are explicitly requested by this specification and will be added to project dependencies (justified exception to the minimalist dependency principle for standard auth/CSRF security).
- Non-finance endpoints (such as `/api/alerts`) remain public and are not broken by global CSRF enforcement.
