# Feature Specification: API v1 Standardization, Header Polish & Dashboard Summary

**Feature Branch**: `040-api-v1-ui-polish`

**Created**: 2026-12-19

**Status**: Draft

**Access-Control Classification**: Preserves existing tiers — **Public (`Login Required: No`)** for `/` and `/api/v1/system`, `/api/v1/wifi`, `/api/v1/torrents*`, `/api/v1/telegram/status`, `/api/v1/alerts*`; **Protected (`Login Required: Yes`)** for `/finance-status` (session) and `/api/v1/financial-status*`, `/api/v1/prompts*` (`@finance_auth_required`).

**Input**: User description: "Standardize all existing API routes under a versioned /api/v1/ namespace across the codebase and documentation, add consistent header emojis and dashboard summaries to both Patoli MotoHub and Finance Status Tracker, and update the project constitution to enforce API versioning going forward..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Standardize All API Endpoints Under `/api/v1/` (Priority: P1)

Every backend API route across Patoli MotoHub and Finance Status Tracker uses the `/api/v1/<resource>` prefix, and all internal callers (frontend JS, background monitors, tests, and docs) are updated to match without altering existing access-control rules.

**Why this priority**: Consistent `/api/v1/` URL versioning prevents breaking future API evolutions and ensures every endpoint follows a single predictable convention.

**Independent Test**: Call every standardized `/api/v1/` endpoint (`system`, `wifi`, `torrents`, `telegram/status`, `alerts`, `financial-status`, `prompts`), verify all frontend dashboard tabs and background alert callers use `/api/v1/`, verify zero unversioned `/api/` callers remain, and confirm public routes stay public while Finance routes enforce `@finance_auth_required`.

**Acceptance Scenarios**:

1. **Given** the Flask application starts, **When** all blueprints are inspected, **Then** every API route begins with `/api/v1/` (`system`, `wifi`, `torrents`, `telegram/status`, `alerts`, `financial-status`, `prompts`) and no unversioned `/api/` API calls remain in frontend JS, background monitors, or tests.
2. **Given** an unauthenticated user visits `/`, **When** the dashboard polls `/api/v1/system`, `/api/v1/torrents`, `/api/v1/wifi`, or `/api/v1/alerts`, **Then** public endpoints respond without requiring login, while `/api/v1/financial-status*` and `/api/v1/prompts*` continue enforcing `@finance_auth_required`.

---

### User Story 2 - Complete `/api/v1/` API Inventory & Documentation Audit (Priority: P1)

The project API documentation (`docs/api.md`) is audited and updated to list 100% of available `/api/v1/` endpoints along with their HTTP methods, Public vs. Secured access tier, and exact usage locations.

**Why this priority**: Accurate API documentation is essential for maintaining both dashboards, Postman collections, and background services.

**Independent Test**: Compare every registered Flask `/api/v1/` route against `docs/api.md` and confirm 100% coverage with HTTP method, path, access tier (`Public` vs. `Secured`), and usage locations.

**Acceptance Scenarios**:

1. **Given** a contributor opens `docs/api.md`, **When** they inspect the API inventory, **Then** every `/api/v1/` endpoint is listed with its HTTP method, standardized path, access tier (`Public` vs. `Secured`), and where it is used.

---

### User Story 3 - Header Emoji Prefixes & Patoli MotoHub Summary Section (Priority: P2)

Both Patoli MotoHub (`/`) and Finance Status Tracker (`/finance-status`) display a consistent `<emoji> | <Dashboard Name>` visual prefix in their headers and shared navigation bar (e.g., `🖥️ | Patoli MotoHub` and `💰 | Finance Status Tracker`), and Patoli MotoHub includes a concise top-level summary block showing at-a-glance system health (server status, CPU/RAM/Battery, and triggered alerts count) matching the Finance Status Tracker's summary style.

**Why this priority**: Visual consistency and an immediate at-a-glance health summary improve scannability across both dashboards on desktop and mobile.

**Independent Test**: Load `/` and `/finance-status`, verify the `<emoji> | <Dashboard Name>` prefix in headers and shared navigation bar links, and verify the Patoli MotoHub summary cards populate live health metrics cleanly in both Light Mode and Dark Mode.

**Acceptance Scenarios**:

1. **Given** a user views `/` or `/finance-status`, **When** the shared navigation bar and page headers render, **Then** both display consistent `<emoji> | <Dashboard Name>` prefixes (`🖥️ | Patoli MotoHub` and `💰 | Finance Status Tracker`).
2. **Given** a user opens Patoli MotoHub (`/`), **When** the dashboard loads, **Then** a concise top-level summary strip displays live at-a-glance server status, CPU/RAM/Battery highlights, and triggered alerts count, styled consistently with Finance Status Tracker summary cards.

---

### User Story 4 - Constitution API Versioning Standard (Priority: P2)

The project constitution explicitly mandates `/api/v1/` URL versioning for all current and future APIs and requires documenting each endpoint's `Public` vs. `Secured` status and usage locations whenever new endpoints are added.

**Why this priority**: Codifying the standard prevents future endpoints from re-introducing unversioned `/api/` paths.

**Independent Test**: Inspect `.specify/memory/constitution.md` for the API Versioning Standard principle.

**Acceptance Scenarios**:

1. **Given** a contributor reviews `.specify/memory/constitution.md`, **When** they check API governance rules, **Then** they find a mandatory rule requiring `/api/v1/...` URL versioning and documentation of `Public` vs. `Secured` status and usage locations for all current and future APIs.

---

### Edge Cases

- What happens if `/api/v1/alerts` is unreachable or returns an error when populating the Patoli MotoHub summary strip? The alerts count falls back cleanly (e.g., `--` or `0`) without breaking the rest of the dashboard.
- What happens on mobile viewports with `<emoji> | <Dashboard Name>` in the shared navigation bar? The labels wrap or align cleanly without awkward line breaks inside the badge/link.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: All existing unversioned API blueprints MUST be standardized under `/api/v1/`: `/api/v1/system`, `/api/v1/wifi`, `/api/v1/torrents` (plus `/files` subroutes), `/api/v1/telegram/status`, and `/api/v1/alerts` (plus `/<id>`), alongside existing `/api/v1/financial-status*` and `/api/v1/prompts*`.
- **FR-002**: All internal references—frontend JS `fetch()` calls, background monitors (`battery_monitor.py`, `system_monitor.py`), `docs/`, and unit tests—MUST be updated to use the `/api/v1/` paths, leaving zero legacy unversioned `/api/` calls.
- **FR-003**: Existing access-control rules MUST be preserved: public `/api/v1/*` endpoints remain accessible without login, while `/api/v1/financial-status*` and `/api/v1/prompts*` continue enforcing `@finance_auth_required`.
- **FR-004**: `docs/api.md` MUST maintain a complete inventory table of 100% of `/api/v1/` endpoints specifying HTTP method, `/api/v1/` path, access tier (`Public` vs. `Secured`), and usage locations.
- **FR-005**: Both Patoli MotoHub (`/`) and Finance Status Tracker (`/finance-status`) MUST display `<emoji> | <Dashboard Name>` prefixes (`🖥️ | Patoli MotoHub` and `💰 | Finance Status Tracker`) in both their page headers and the shared top navigation bar.
- **FR-006**: Patoli MotoHub (`/`) MUST include a concise top-level summary section (styled consistently with Finance Status Tracker summary cards) showing at-a-glance system health (server status, CPU/RAM/Battery, and triggered alerts count).
- **FR-007**: `.specify/memory/constitution.md` MUST be updated to mandate `/api/v1/...` URL versioning for all current and future APIs, along with documenting `Public` vs. `Secured` status and usage locations when new endpoints are added.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of Flask API routes use the `/api/v1/` prefix, and zero unversioned `/api/` calls remain in frontend JS, background monitors, or tests.
- **SC-002**: 100% of `/api/v1/` endpoints are documented in `docs/api.md` with HTTP method, path, access tier, and usage location.
- **SC-003**: Both dashboards display `<emoji> | <Dashboard Name>` prefixes consistently across headers and shared navigation bar, and Patoli MotoHub displays the live summary strip cleanly in Light/Dark Mode.
- **SC-004**: `.specify/memory/constitution.md` explicitly mandates `/api/v1/` versioning and endpoint inventory documentation.

## Assumptions

- `modules/financial_status.py` (`/api/v1/financial-status*`) and `modules/prompts.py` (`/api/v1/prompts*`) are already on `/api/v1/` and keep their resource names (rather than renaming `financial-status` to `finance`, which would break existing Finance tests and UI).
- `app.py` and `modules/auth.py` continue serving `/`, `/finance-status`, `/login`, and `/logout` as HTML/UI routes (not APIs).
