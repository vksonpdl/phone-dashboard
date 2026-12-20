# Auth & Finance Access Contract

## Public Routes (`Login Required: No`)
- `GET /` → `200` (Patoli MotoHub dashboard)
- `GET /api/system`, `/api/wifi`, `/api/torrents`, `/api/telegram/*`, `/api/alerts*` → public (no Finance login or CSRF required)

## Auth Routes
- `GET /login`: Renders mobile-friendly Patoli MotoHub-styled login form with `csrf_token`, optional `?next=` target, and link back to `/`.
- `POST /login`: Validates `csrf_token`, `username` (`FINANCE_USER`), and `password` (`FINANCE_PASS_HASH` via `check_password_hash`).
  - Valid: Calls `login_user(...)` and redirects to safe local `next` URL (default `/finance-status`).
  - Invalid: Re-renders `/login` (`401`) with error message.
- `POST /logout`: Validates `csrf_token`, calls `logout_user()`, and redirects to `/`.

## Protected Finance Routes (`Login Required: Yes`)
- `GET /finance-status`:
  - Logged out → `302` redirect to `/login?next=/finance-status`
  - Logged in → `200` Finance Status Tracker SPA with `<meta name="csrf-token">` and header Logout form
- `GET /api/v1/financial-status*`, `GET /api/v1/prompts*`:
  - Logged out → `401` JSON `{"error": "Authentication required"}`
  - Logged in → `200` JSON
- `POST / PUT / PATCH / DELETE` on `/api/v1/financial-status*` and `/api/v1/prompts*`:
  - Logged out → `401` JSON `{"error": "Authentication required"}`
  - Logged in, missing/invalid `X-CSRFToken` → `400`
  - Logged in, valid `X-CSRFToken` → normal API response
