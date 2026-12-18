# Research: Alerts Management

## 1. PostgreSQL Connection & Lazy Schema Pattern
- **Decision**: Reuse `modules.financial_status._open_connection()`, `ValidationError`, and `DatabaseUnavailableError` in `modules/alerts.py`, with a thread-safe `_ensure_schema(conn)` matching `modules/prompts.py`.
- **Rationale**: Keeps all PostgreSQL-backed modules consistent, avoids duplicating connection/env-var parsing logic, and ensures non-DB dashboard tabs remain functional when PostgreSQL is unavailable.
- **Alternatives considered**: Creating a separate connection pool in `modules/alerts.py` (rejected to avoid duplicate DB config logic).

## 2. Server-Side Sorting & Pagination
- **Decision**: Map `sort_by` strictly via an allowlist dictionary (`{"created_at": "created_at", "alert_type": "alert_type", "alert_message": "alert_message"}`) and `sort_order` strictly to `"ASC"` or `"DESC"` (defaulting to `created_at DESC`), using `LIMIT %s OFFSET %s` and `COUNT(*)`.
- **Rationale**: Eliminates SQL injection risk on dynamic `ORDER BY` clauses while supporting fast server-side sorting and pagination.

## 3. Authentication Middleware Integration
- **Decision**: Protect `/api/alerts` routes with a clean auth guard compatible with both Google OAuth session (`session.get("user_email")` / `g.user`) and `X-API-Key` header (`hmac.compare_digest` against configured `API_KEY`), delegating seamlessly when global app-level auth middleware is active and enforcing auth whenever auth env vars are configured.
- **Rationale**: Ensures both browser sessions on **Patoli MotoHub-dashboard** and external API callers using `X-API-Key` work securely across environments.

## 4. Patoli MotoHub UI Theme & Confirmation Modal
- **Decision**: Add `[data-theme="light"]` CSS variable overrides and a header theme toggle in `static/index.html` / `static/style.css`, plus an in-page confirmation modal (`Confirm` / `Cancel`) for **Delete** and **Clear All** actions.
- **Rationale**: Satisfies both the Dark/Light mode requirement and Constitution Principle VIII without adding any external CSS/JS libraries.
