# Data Model: Dual Authentication for Finance Status Tracker APIs

No database tables are added or modified.

## Configuration Variables (`.env.example`)
- `FINANCE_API_TOKEN`: Secret Bearer token for direct programmatic access to `/api/v1/financial-status*` and `/api/v1/prompts*`.
- `FINANCE_USER`: Username for browser `/login`.
- `FINANCE_PASS_HASH`: Werkzeug password hash for browser `/login`.
- `SECRET_KEY`: Flask session & CSRF signing key.
