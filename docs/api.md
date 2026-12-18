# API & Configuration Reference

Phone Dashboard serves a static frontend and RESTful JSON APIs on port `8080` (`0.0.0.0:8080` by default).

## HTTP Endpoints

### Dashboard UI

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/` | Serves `static/index.html` | `app.py` |
| `GET` | `/finance-status` | Serves the Finance Status SPA (`static/finance-status.html`) | `modules/finance_status_ui.py` |

### System Info (`modules/system_info.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/system` | Returns `ram`, `storage` (list), `battery`, and `device` (including `phone_ip.ipv4` and `phone_ip.ipv6`). | `modules/system_info.py` |

### Wi-Fi & Devices (`modules/wifi.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/wifi` | Returns `wifi` connection status (`connected`, `ssid`, `rssi`, `ip_address`, `gateway`, `frequency_band`, `link_speed`, `connection_duration`) and `devices` list (`hostname`, `ip_address`, `mac_address`, `connection_duration`). | `modules/wifi.py` |

### Torrents (`modules/torrents.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/torrents` | Returns `{"ok": true, "raw": "...", "items": [...]}` or `{"ok": false, "error": "...", "raw": ""}` on error. | `modules/torrents.py` |
| `GET` | `/api/torrents/<int:torrent_id>/files` | Lists completed, wanted files for `torrent_id` (`id`, `name`, `size`, `url`). Returns `404`/`500`/`502`/`504` on error. | `modules/torrents.py` |
| `GET` | `/api/torrents/<int:torrent_id>/files/<int:file_index>` | Downloads the completed file as an attachment. Returns `404` if unavailable. | `modules/torrents.py` |

### Telegram Bot (`modules/telegram_bot.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/telegram/status` | Returns `{"running": true/false, "enabled": true/false}` reflecting whether the bot is enabled via `TELGRAM_BOT_ENABLE` and polling. | `modules/telegram_bot.py` |

### Monthly Financial Status Tracker (`modules/financial_status.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `POST` | `/api/v1/financial-status` | Atomically creates a non-empty list of monthly snapshots (`201`, `400`, `409`, `503`). | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status` | Lists snapshots with optional `yearMonth`, `typeOfFund`, `assetClassType` query filters (`200`, `400`, `503`). | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status/<int:record_id>` | Retrieves a single snapshot by ID (`200`, `404`, `503`). | `modules/financial_status.py` |
| `PUT` | `/api/v1/financial-status/<int:record_id>` | Updates a snapshot, preserving `createdDateTime` and refreshing `lastUpdatedTime` (`200`, `400`, `404`, `409`, `503`). | `modules/financial_status.py` |
| `DELETE` | `/api/v1/financial-status/<int:record_id>` | Deletes a snapshot by ID (`200`, `404`, `503`). | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status/lookups` | Returns seeded `typeOfFund` (6) and active `assetClassType` lookup lists (`200`, `503`). | `modules/financial_status.py` |
| `GET` | `/api/v1/financial-status/mappings` | Returns allowed `typeOfFund` to `assetClassType` mappings (`?includeInactive=true` includes soft-deleted asset classes) (`200`, `503`). | `modules/financial_status.py` |
| `POST` | `/api/v1/financial-status/mappings` | Creates a new `assetClassType` mapped to one or more `typeOfFund` entries (`201`, `400`, `409`, `503`). | `modules/financial_status.py` |
| `PATCH` | `/api/v1/financial-status/asset-classes/<int:asset_id>/status` | Soft deletes (`isActive: false`) or re-activates (`isActive: true`) an `assetClassType` (`200`, `400`, `404`, `503`). | `modules/financial_status.py` |
| `GET` | `/api/v1/prompts` | Lists all saved reusable prompts ordered by `updated_at DESC, id DESC` (`200`, `503`). | `modules/prompts.py` |
| `POST` | `/api/v1/prompts` | Creates a new prompt with unique `title` and multi-line `promptText` (`201`, `400`, `409`, `503`). | `modules/prompts.py` |
| `PUT` / `PATCH` | `/api/v1/prompts/<int:prompt_id>` | Updates an existing prompt's `title` and/or `promptText` with uniqueness validation (`200`, `400`, `404`, `409`, `503`). | `modules/prompts.py` |
| `DELETE` | `/api/v1/prompts/<int:prompt_id>` | Deletes a prompt by ID (`200`, `404`, `503`). | `modules/prompts.py` |

---

## Environment Variables

All four Telegram variables below are required at startup **only when `TELGRAM_BOT_ENABLE` is enabled** (default `true`). When `TELGRAM_BOT_ENABLE=false`, Telegram variables are not required.

| Variable | Required | Description | Example |
| --- | --- | --- | --- |
| `TELGRAM_BOT_ENABLE` | No (default `true`) | Enables (`true`) or disables (`false`, `0`, `no`, `off`) the Telegram bot listener. | `false` |
| `BOT_TOKEN` | When bot enabled | Telegram Bot API token from `@BotFather`. | `123456:ABC-DEF...` |
| `ALLOWED_USER_ID` | When bot enabled | Numeric Telegram user ID authorized to interact with the bot. | `123456789` |
| `DOWNLOAD_DIR` | When bot enabled | Directory where Telegram-triggered torrent downloads are saved. | `/data/data/com.termux/files/home/downloads` |
| `TRANSMISSION_REMOTE` | When bot enabled | Path or command name for `transmission-remote` used by the Telegram bot. | `/data/data/com.termux/files/usr/bin/transmission-remote` |
| `SPRING_DATASOURCE_SAVIGS_URL` | For Financial Status | PostgreSQL connection URL (supports `postgresql://` or `jdbc:postgresql://`; `DATABASE_URL` also supported as fallback). | `jdbc:postgresql://localhost:5432/phone_dashboard` |
| `SPRING_DATASOURCE_USERNAME` | For Financial Status | PostgreSQL username (optional if embedded in DSN). | `postgres` |
| `SPRING_DATASOURCE_PASSWORD` | For Financial Status | PostgreSQL password (optional if embedded in DSN). | *(secret)* |

> **Note**: `modules/torrents.py` uses the constant `/data/data/com.termux/files/usr/bin/transmission-remote` for web API torrent queries.

---

## Security & Credential Handling

- **Never commit secrets**: Do not hardcode `BOT_TOKEN` or `ALLOWED_USER_ID` in source files or commit `.env*` files to version control.
- **Network exposure**: Because `app.py` binds to `0.0.0.0:8080` without web-level authentication, run the server only on trusted local/private networks and avoid port-forwarding it to the public internet.

---

## Alerts API (`modules/alerts.py`)

Protected by Google OAuth session or `X-API-Key` header (when `API_KEY` / `ALLOWED_USER_EMAIL` / `GOOGLE_CLIENT_ID` is configured):

- `GET /api/alerts?page=1&page_size=10&sort_by=created_at&sort_order=desc` — Returns `{ "alerts": [...], "total_count", "page", "page_size", "total_pages" }`.
- `POST /api/alerts` — Creates an alert (`alert_type`: `INFO` | `WARN` | `ERROR`, non-empty `alert_message`).
- `DELETE /api/alerts/<id>` — Deletes a single alert (`404` if not found).
- `DELETE /api/alerts` — Clears all alerts.
