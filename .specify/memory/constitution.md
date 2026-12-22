<!--
Sync Impact Report:
- Version change: 1.8.0 -> 1.9.0
- Modified principles: N/A
- Added sections: Core Principles (XIV. Mandatory Type-Aware Table Sorting)
- Removed sections: N/A
- Follow-up TODOs: None
-->

# Phone Dashboard Constitution

## Core Principles

### I. Modular Blueprint Architecture
Every backend feature or domain (e.g., system info, telegram bot, torrents) is encapsulated as a standalone Flask Blueprint within the `modules/` directory. The main application (`app.py`) automatically discovers and registers all valid non-private module blueprints on startup. Modules must be self-contained and independently maintainable.

### II. Lightweight Vanilla Frontend
The user interface resides in the `static/` directory (`index.html`, `style.css`), communicating via clean RESTful JSON endpoints provided by Flask blueprints. Avoid heavy frontend build tools, complex UI frameworks, or unnecessary asset pipelines unless explicitly required by feature specifications.

### III. Robust Error Resilience & Fallbacks
Because the application runs in various environments (including non-Android or resource-restricted execution contexts), all hardware, OS-specific calls (`getprop`, `/proc`, `/sys/class`), and external tool integrations must implement robust exception handling and fallback responses (e.g., returning default or safe values when system files or binaries are unavailable).

### IV. Minimalist Dependency Policy
Rely strictly on the Python standard library and Flask. Do not introduce alternative libraries, bloated third-party packages, or alternative frameworks without explicit project justification. Package hierarchy and language version must remain strictly aligned with existing project conventions.

### V. Simplicity & Maintainability
Adhere strictly to YAGNI ("You Aren't Gonna Need It"). Keep code concise, readable, and tightly focused on core functionality. Do not modify unrelated classes, introduce speculative abstractions, or rewrite working legacy code.

### VI. Documentation Synchronization
Project documentation is a first-class artifact and must remain accurate and synchronized with the codebase at all times. Any change to features, modules, endpoints, configuration, dependencies, or workflows requires reviewing existing documentation and updating it in the same change set when affected.

### VII. Telegram Feature Gating
All Telegram features—including bot polling, command and menu handlers, background schedulers, and outbound Telegram notifications—MUST respect `TELGRAM_BOT_ENABLE` and remain completely disabled whenever `TELGRAM_BOT_ENABLE` is `false` (case-insensitive, or `0`/`no`/`off`). When disabled, Telegram components MUST NOT start background threads, dispatch Telegram API calls, or require Telegram-specific environment variables (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`), allowing local and non-Telegram deployments (such as laptop mode) to run cleanly.

### VIII. Mandatory Confirmation for Data-Modifying UI Actions
Every UI button click or action across the entire application that modifies persisted or application data—including creating/inserting, updating/editing, saving, soft-deleting, re-activating, or permanently deleting records—MUST display a confirmation popup before executing the mutation. The confirmation popup MUST include both a **Confirm** button (which proceeds with the requested action) and a **Cancel** button (which closes the popup and aborts without making any changes), preventing accidental data modifications.

### IX. Dual-Channel Alerting & Fault Isolation
Whenever any application alert is triggered, the alerting workflow MUST automatically perform both of the following actions independently:
- **Database Persistence**: Call `POST /api/alerts` (using the configured authentication, such as the `X-API-Key` header for internal calls) to persist the record in the `alerts` table with `alert_type` (`INFO`, `WARN`, or `ERROR`) and `alert_message`.
- **Telegram Notification**: When `TELGRAM_BOT_ENABLE` is enabled (`true`), send a Telegram message to `ALLOWED_USER_ID` (using `BOT_TOKEN`) containing both `alert_type` and `alert_message` (and skip Telegram dispatch entirely when `TELGRAM_BOT_ENABLE` is `false`, per Principle VII).
- **Fault Isolation**: Both steps MUST execute independently so that a Telegram API failure never prevents persisting the alert to the database, and a database persistence failure never prevents sending the Telegram notification. Any failure in either channel MUST be logged gracefully without crashing or interrupting the main application flow.

### X. Telegram Actions Tab Synchronization
Any future addition, modification, or removal of Telegram bot commands, interactive menu actions, outbound alerts, or automated Telegram messages MUST also update the **Telegram Actions** tab in Patoli MotoHub-dashboard (`static/index.html`) in the same change so the in-app reference documentation remains synchronized with the implementation.

### XI. Dashboard Access-Control Classification Check
Every new dashboard, sub-dashboard, or module specification MUST explicitly evaluate and declare its access-control tier (`Login Required: Yes` or `Login Required: No`) upfront before planning or implementation begins:
- **Public (`Login Required: No`)**: Read-only operational/system monitoring dashboards (e.g., core Patoli MotoHub server health, CPU/RAM metrics, Triggered Alerts, Telegram Actions) that do not expose personal financial records or destructive administrative controls. Must remain accessible without requiring login.
- **Protected (`Login Required: Yes`)**: Dashboards or modules handling sensitive personal data (such as the Finance Status Tracker) or privileged state-changing operations MUST enforce `@login_required` on all UI routes and `/api/*` endpoints (returning HTTP `401` JSON for unauthenticated API calls and redirecting UI routes to `/login?next=...`), plus CSRF protection (`X-CSRFToken` / form token) on all mutating requests.

### XII. New Dashboard Navigation & Telegram URL Registration
Whenever any new dashboard, sub-dashboard, or top-level module is added to Patoli MotoHub, it MUST satisfy both of the following alongside Principle XI:
1. **Shared Navigation Bar Inclusion**: The new dashboard MUST include the shared top navigation bar (`<nav class="global-nav">` + `/static/shared-nav.css`) and MUST be added as a navigation link across all existing dashboards (`static/index.html`, `static/finance-status.html`, and any subsequent dashboards) so every dashboard can navigate directly to every other dashboard.
2. **Telegram Device Info Message URL Registration**: The new dashboard's direct URL/route (using the device's configured host/Tailscale/IP address and port) MUST be appended to the Telegram device info/status report message (`format_device_info()` in `modules/telegram_bot.py`) so all active dashboard links are immediately accessible from Telegram.

### XIII. API Versioning Standard
All current and future backend REST API endpoints across Patoli MotoHub MUST use explicit URL versioning under `/api/v1/<resource>` (never unversioned `/api/<resource>`). Whenever any endpoint is added or modified, `docs/api.md` MUST be updated in the same change to document its HTTP method, standardized `/api/v1/` path, access tier (`Public` vs. `Secured`), and usage locations.

### XIV. Mandatory Type-Aware Table Sorting
All UI data tables across existing and future Patoli MotoHub modules MUST support interactive, type-aware clickable column-header sorting that toggles between ascending (`▲`) and descending (`▼`) order with clear visual sort-direction indicators. Date columns MUST sort chronologically, currency and numeric columns MUST sort numerically, and text/status columns MUST sort case-insensitively.

## Technology & Architecture Constraints

- **Language & Runtime**: Python 3.x.
- **Framework**: Flask (lightweight WSGI web framework).
- **Architecture**: Modular Blueprint pattern (`modules/*.py` auto-discovered by `app.py`).
- **Frontend**: Plain HTML (`static/index.html`) and Vanilla CSS (`static/style.css`).
- **External Interfaces**: REST JSON APIs over HTTP, supporting standard system/device interactions and helper utilities.

## Development Workflow & Conventions

- **Codebase Adoption**: Inspect existing codebase and adopt its current architecture, conventions, and style.
- **Alignment**: Keep language version, build tool, package hierarchy, and testing framework strictly aligned with what is already present in this repo.
- **Non-Regression**: Do not introduce alternative libraries, modify unrelated classes, or rewrite working legacy code.
- **Verification**: Ensure all additions integrate cleanly with the existing auto-discovery mechanism and follow established error-handling patterns.
- **Documentation Review & Update**: Every change (feature addition, bug fix affecting behavior, configuration change, or architectural update) must include a review of project documentation and corresponding updates to keep user, setup, API, and contributor docs accurate.

## Governance

- **Supremacy**: This constitution supersedes all other informal practices and development habits within the project.
- **Amendments**: Amendments require documented rationale, semantic version increments, and impact analysis via Sync Impact Reports.
- **Compliance Review**: All code contributions, reviews, and architectural changes must verify compliance with these core principles and constraints, including confirming that project documentation has been reviewed and updated as needed.

**Version**: 1.9.0 | **Ratified**: 2026-11-16 | **Last Amended**: 2026-12-22
