# Data Model: Finance Status Tracker Authentication & CSRF Protection

No new database tables are required. Authentication uses a single environment-configured user session.

## Entities & Configuration

1. **`FinanceUser` (`flask_login.UserMixin`)**:
   - `id`: `FINANCE_USER` string from environment.
   - Verified against `FINANCE_PASS_HASH` using `werkzeug.security.check_password_hash`.

2. **Environment Variables**:
   - `SECRET_KEY`: Flask session signing secret (loaded from `.env` / environment).
   - `FINANCE_USER`: Authorized username for Finance Status Tracker.
   - `FINANCE_PASS_HASH`: Werkzeug password hash (`pbkdf2:sha256:...` or `scrypt:...`).

3. **Flask Session Cookie Settings**:
   - `SESSION_COOKIE_HTTPONLY = True`
   - `SESSION_COOKIE_SAMESITE = "Lax"`
