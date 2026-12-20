# Data Model: API v1 Standardization, Header Polish & Dashboard Summary

No database tables or schemas are modified.

## Standardized `/api/v1/` Resource Prefixes
- `/api/v1/system` (`Public`)
- `/api/v1/wifi` (`Public`)
- `/api/v1/torrents` (`Public`)
- `/api/v1/telegram` (`Public`)
- `/api/v1/alerts` (`Public`)
- `/api/v1/financial-status` (`Secured` via `@finance_auth_required`)
- `/api/v1/prompts` (`Secured` via `@finance_auth_required`)
