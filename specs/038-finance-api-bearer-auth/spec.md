# Feature Specification: Dual Authentication for Finance Status Tracker APIs

**Feature Branch**: `038-finance-api-bearer-auth`

**Created**: 2026-12-19

**Status**: Draft

**Access-Control Classification**: **Protected (Login Required: Yes)** for Finance Status Tracker UI (browser session only) and Finance Status Tracker APIs (Bearer Token **or** browser session + CSRF); **Public (Login Required: No)** for Core Patoli MotoHub Dashboard and non-finance endpoints.

**Input**: User description: "Implement dual authentication via a custom @finance_auth_required decorator exclusively on the secured Finance Status Tracker API endpoints (/api/finance/*) within the Patoli MotoHub Flask application, enabling direct API access using os.environ.get('FINANCE_API_TOKEN') alongside existing Flask-Login browser sessions while leaving all public routes and UI pages untouched..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Direct Programmatic Access to Finance APIs via Bearer Token (Priority: P1)

An operator or script calls Finance Status Tracker API endpoints directly from Postman, `curl`, or automation using `Authorization: Bearer <FINANCE_API_TOKEN>` without needing a browser login session or CSRF token.

**Why this priority**: Programmatic API access via a static Bearer token avoids the multi-step browser login + CSRF cookie workflow in API clients like Postman while keeping personal financial data strictly protected.

**Independent Test**: Send `GET`, `POST`, `PUT`, `PATCH`, and `DELETE` requests to Finance API endpoints with `Authorization: Bearer <FINANCE_API_TOKEN>` (without cookies or `X-CSRFToken`) and confirm they succeed; send requests with a missing, malformed, or wrong Bearer token and confirm HTTP `401` JSON is returned.

**Acceptance Scenarios**:

1. **Given** `FINANCE_API_TOKEN` is configured in the environment, **When** a client sends `GET`, `POST`, `PUT`, `PATCH`, or `DELETE` to a secured Finance API endpoint with `Authorization: Bearer <FINANCE_API_TOKEN>` and no session cookie or CSRF header, **Then** the request is authenticated and proceeds to the endpoint handler.
2. **Given** a client sends a request to a secured Finance API endpoint with an incorrect, empty, or malformed `Authorization` header (and no active browser session), **When** the server evaluates authentication, **Then** it rejects the request with HTTP `401 Unauthorized` JSON (`{"error": "Authentication required"}`).

---

### User Story 2 - Browser Session + CSRF Compatibility & Public Route Isolation (Priority: P1)

Existing browser users signed into `/finance-status` continue using all Finance UI views and API `fetch()` calls via their session cookie and `X-CSRFToken` header, while Finance HTML views remain browser-session-only and core Patoli MotoHub routes remain public.

**Why this priority**: Adding Bearer token support for API clients must not weaken browser CSRF protection, expose HTML UI pages to Bearer auth, or affect public operational dashboards.

**Independent Test**: Sign in via `/login`, perform Finance UI `GET` and mutating `fetch()` calls with `X-CSRFToken` (verify success), send a mutating Finance API call with a session cookie but missing/invalid `X-CSRFToken` (verify HTTP `400` JSON), verify `/finance-status` with a Bearer token still redirects to `/login`, and verify `/` and non-finance endpoints remain public.

**Acceptance Scenarios**:

1. **Given** an authenticated browser session on `/finance-status`, **When** the browser sends `GET` or mutating (`POST`, `PUT`, `PATCH`, `DELETE`) Finance API requests with a valid `X-CSRFToken` header, **Then** the requests succeed.
2. **Given** an authenticated browser session without a valid `X-CSRFToken` header (and no valid Bearer token), **When** a mutating (`POST`, `PUT`, `PATCH`, `DELETE`) Finance API request is sent, **Then** the server returns HTTP `400` JSON (`{"error": "Invalid or missing CSRF token"}`).
3. **Given** an unauthenticated request to `/finance-status` (even if an `Authorization: Bearer ...` header is sent), **When** the UI route is evaluated, **Then** it redirects to `/login?next=/finance-status` rather than accepting Bearer auth.
4. **Given** an unauthenticated request to `/` or any non-finance endpoint, **When** requested, **Then** it loads publicly without authentication.

---

### Edge Cases

- What happens if `FINANCE_API_TOKEN` is unset or empty in the environment? Path A (Bearer token authentication) is effectively disabled so an empty `Authorization: Bearer ` header can never authenticate; requests fall through to session+CSRF (Path B) or `401` JSON rejection (Path C).
- What happens if a request sends *both* an invalid Bearer token and no session? It fails Path A and Path B and returns `401` JSON (`{"error": "Authentication required"}`).
- What happens if a request sends a valid Bearer token *alongside* an expired session cookie? Path A succeeds immediately in constant time without checking session or CSRF.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a reusable `@finance_auth_required` mechanism applied exclusively to secured Finance Status Tracker backend API endpoints (`/api/v1/financial-status*` and `/api/v1/prompts*`) and NOT to public Patoli MotoHub routes (`/`), Triggered Alerts, Telegram Actions, or any non-finance endpoints.
- **FR-002**: Finance Status Tracker HTML UI routes (`/finance-status`) MUST remain protected strictly by browser session authentication (redirecting unauthenticated requests to `/login?next=...`) and MUST NOT accept Bearer tokens.
- **FR-003**: `@finance_auth_required` MUST evaluate incoming requests in three ordered paths:
  - **Path A (Direct Bearer Token)**: Read expected token from environment (`FINANCE_API_TOKEN`). If the request includes `Authorization: Bearer <token>` and `FINANCE_API_TOKEN` is non-empty, verify using constant-time comparison; if valid, allow immediately without session cookie or CSRF token.
  - **Path B (Browser Session + CSRF)**: If no valid Bearer token is present, verify the user has an active authenticated browser session. For mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`), validate the `X-CSRFToken` header; if missing or invalid, return HTTP `400` JSON (`{"error": "Invalid or missing CSRF token"}`). Otherwise allow the request to proceed.
  - **Path C (Unauthenticated Rejection)**: If neither a valid Bearer token nor an active browser session is present, return HTTP `401` JSON (`{"error": "Authentication required"}`) without redirecting to an HTML login page.
- **FR-004**: Secured Finance API blueprints MUST be exempted from global automatic CSRF enforcement so Bearer-authenticated `POST`/`PUT`/`PATCH`/`DELETE` requests reach `@finance_auth_required` before CSRF rejection, while browser-session mutations remain CSRF-validated inside `@finance_auth_required`.
- **FR-005**: `FINANCE_API_TOKEN` (alongside existing Finance auth variables) MUST be documented in `.env.example` without real secrets, and no token values may ever be hardcoded in source files.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of unauthenticated requests (no session cookie and no valid `Authorization: Bearer` header) to Finance API endpoints return HTTP `401` JSON.
- **SC-002**: 100% of `GET`, `POST`, `PUT`, `PATCH`, and `DELETE` requests to Finance API endpoints with a valid `Authorization: Bearer <FINANCE_API_TOKEN>` header bypass cookie/CSRF requirements and succeed.
- **SC-003**: 100% of requests with an incorrect or malformed Bearer token (and no session) return HTTP `401` JSON.
- **SC-004**: 100% of browser-session mutating Finance API calls without a valid `X-CSRFToken` return HTTP `400` JSON, while valid browser UI `fetch()` calls continue working seamlessly.
- **SC-005**: 100% of public Patoli MotoHub routes and non-finance APIs remain accessible without authentication.

## Assumptions

- In this codebase, the secured Finance Status Tracker backend APIs are mounted at `/api/v1/financial-status*` (`modules/financial_status.py`) and `/api/v1/prompts*` (`modules/prompts.py`), and the Finance UI is at `/finance-status` (`modules/finance_status_ui.py`). `@finance_auth_required` will protect all routes in both Finance API blueprints.
- `.env.example` will be created in the repository root documenting `FINANCE_API_TOKEN`, `FINANCE_USER`, `FINANCE_PASS_HASH`, and `SECRET_KEY` (with placeholder values only).
