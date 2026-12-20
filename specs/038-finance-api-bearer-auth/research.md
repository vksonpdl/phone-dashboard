# Research: Dual Authentication for Finance Status Tracker APIs

## 1. `@finance_auth_required` Evaluation Order
- **Decision**: Implement `finance_auth_required(view_fn)` in `modules/auth.py` evaluating:
  1. **Path A (Direct Bearer Token)**: Read `FINANCE_API_TOKEN` from `os.environ`. If non-empty and `Authorization` starts with `"Bearer "`, compare with `hmac.compare_digest`. Valid -> proceed immediately without cookie or CSRF.
  2. **Path B (Browser Session + CSRF)**: If `current_user.is_authenticated`, validate `X-CSRFToken` header via `flask_wtf.csrf.validate_csrf` on `POST`, `PUT`, `PATCH`, `DELETE` (returning `400` JSON `{"error": "Invalid or missing CSRF token"}` on `ValidationError`/`CSRFError`). Valid or safe HTTP method -> proceed.
  3. **Path C (Unauthenticated Rejection)**: Return `401` JSON `{"error": "Authentication required"}`.
- **Rationale**: Allows Postman/scripts to call Finance APIs with a single `Authorization: Bearer <FINANCE_API_TOKEN>` header while keeping browser session mutations strictly CSRF-protected.

## 2. Selective `CSRFProtect` Exemption
- **Decision**: Exempt `financial_status` and `prompts` blueprints via `csrf.exempt(bp_obj)` inside `init_auth(app)` alongside non-finance blueprints, leaving `CSRFProtect` active globally on `/login` and `/logout`.
- **Rationale**: Without exempting the Finance API blueprints from Flask-WTF's global `before_request` hook, Bearer-authenticated `POST`/`PUT`/`DELETE` requests would be rejected with HTTP `400` before reaching `@finance_auth_required`. Browser-session mutations remain protected by `validate_csrf()` inside `@finance_auth_required` Path B.

## 3. UI & Public Route Isolation
- **Decision**: Keep `@login_required` on `/finance-status` (`modules/finance_status_ui.py`) without `@finance_auth_required`, and leave `/`, Triggered Alerts, Telegram Actions, and all non-finance endpoints public.
- **Rationale**: Ensures HTML UI views never accept Bearer tokens and public operational routes remain frictionless.
