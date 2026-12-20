# Research: Finance Status Tracker Authentication & CSRF Protection

## 1. Selective Flask-Login Protection (Finance Only)
- **Decision**: Create `modules/auth.py` with `init_auth(app)` configuring `Flask-Login` (`LoginManager`), `FinanceUser(UserMixin)`, `/login` (`GET`, `POST`), and `/logout` (`POST`). Protect only `modules/finance_status_ui.py` (`/finance-status`), `modules/financial_status.py` (`/api/v1/financial-status*`), and `modules/prompts.py` (`/api/v1/prompts*`) using `@login_required` / `before_request` checks.
- **Rationale**: Keeps `/` and all non-finance endpoints (`/api/system`, `/api/wifi`, `/api/torrents`, `/api/alerts`, `/api/telegram/*`) 100% public without login prompts.
- **Custom Unauthorized Handler**: `@login_manager.unauthorized_handler` checks `request.path.startswith("/api/")` — returning JSON `{"error": "Authentication required"}` with HTTP `401` for APIs, and redirecting to `/login?next=<target>` for UI routes.

## 2. Selective Flask-WTF CSRF Protection
- **Decision**: Enable `CSRFProtect(app)` globally in `init_auth(app)`, and call `csrf.exempt(bp)` on non-finance blueprints (`alerts`, `system_info`, `wifi`, `torrents`, `telegram_bot`) so only `/login`, `/logout`, `/api/v1/financial-status*`, and `/api/v1/prompts*` enforce CSRF tokens.
- **Rationale**: Satisfies strict CSRF protection (`HTTP 400` on missing/invalid `X-CSRFToken`) for all Finance and auth mutations without breaking public Triggered Alerts (`POST`/`DELETE /api/alerts`) or internal alert callers.
- **Alternatives considered**: Applying CSRF only via manual decorator — `CSRFProtect` with explicit blueprint exemption for public non-finance blueprints is cleaner, battle-tested, and uses standard Flask-WTF `X-CSRFToken` header validation.

## 3. Environment Credential & Cookie Configuration
- **Decision**: Add a lightweight `.env` loader in `modules/auth.py` (using `os.environ.setdefault` so real env vars take precedence in tests/containers). Validate `FINANCE_USER` and `FINANCE_PASS_HASH` (via `werkzeug.security.check_password_hash`). Configure `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`, and `SECRET_KEY` from `os.environ.get("SECRET_KEY")` (falling back to ephemeral `os.urandom(32)` only if unset, never a hardcoded literal).
- **Rationale**: Avoids needing `python-dotenv` while supporting `.env` files seamlessly and keeping secrets out of source code.

## 4. Frontend CSRF & Logout Integration
- **Decision**: Serve `static/finance-status.html` via `render_template_string` in `modules/finance_status_ui.py` so `<meta name="csrf-token" content="{{ csrf_token() }}">` and the Logout form's hidden `csrf_token` are populated on every authenticated page load. Wrap mutating `fetch()` calls in `static/finance-status.js` with a `financeFetch()` helper that attaches `"X-CSRFToken"` and redirects to `/login?next=/finance-status` on `401`.
- **Rationale**: Zero extra round-trips for CSRF token fetching and seamless integration with existing vanilla JS.
