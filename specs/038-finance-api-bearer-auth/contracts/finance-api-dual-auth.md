# Contract: `@finance_auth_required` on Secured Finance APIs

## Protected Endpoints
- All routes in `modules/financial_status.py` (`/api/v1/financial-status*`)
- All routes in `modules/prompts.py` (`/api/v1/prompts*`)

## Authentication Outcomes
| Request Context | Method | Result |
|---|---|---|
| Valid `Authorization: Bearer <FINANCE_API_TOKEN>` | Any | Allowed immediately (no cookie or `X-CSRFToken` needed) |
| Invalid/malformed `Authorization: Bearer ...` (no session) | Any | `401` JSON `{"error": "Authentication required"}` |
| Active Flask-Login session | `GET` / `HEAD` / `OPTIONS` | Allowed |
| Active Flask-Login session + valid `X-CSRFToken` | `POST` / `PUT` / `PATCH` / `DELETE` | Allowed |
| Active Flask-Login session + missing/invalid `X-CSRFToken` | `POST` / `PUT` / `PATCH` / `DELETE` | `400` JSON `{"error": "Invalid or missing CSRF token"}` |
| No Bearer token and no active session | Any | `401` JSON `{"error": "Authentication required"}` |

## Unchanged Routes
- `GET /finance-status`: Browser session only (`@login_required` → `302` to `/login?next=/finance-status` even if `Authorization: Bearer ...` is sent).
- `/`, `/api/system`, `/api/wifi`, `/api/torrents`, `/api/alerts`, `/api/telegram/*`: Public (`Login Required: No`).
