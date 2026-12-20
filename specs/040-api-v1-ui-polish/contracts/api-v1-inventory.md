# Contract: Standardized `/api/v1/` API Inventory

## Public Endpoints (`Login Required: No`)
- `GET /api/v1/system` — Patoli MotoHub System Overview + Summary strip
- `GET /api/v1/wifi` — Patoli MotoHub Wi-Fi Dashboard tab
- `GET /api/v1/torrents` — Patoli MotoHub Torrent Status tab
- `GET /api/v1/torrents/<id>/files` — Torrent completed file listing
- `GET /api/v1/torrents/<id>/files/<idx>` — Torrent file download
- `GET /api/v1/telegram/status` — Telegram bot runtime status
- `GET /api/v1/alerts` — Triggered Alerts tab + Summary strip count
- `POST /api/v1/alerts` — Internal battery/system monitors + API callers
- `DELETE /api/v1/alerts/<id>` — Triggered Alerts row Delete
- `DELETE /api/v1/alerts` — Triggered Alerts Clear All

## Secured Finance Endpoints (`Login Required: Yes` — `@finance_auth_required`: Bearer `FINANCE_API_TOKEN` or Session + `X-CSRFToken`)
- `GET /api/v1/financial-status`
- `POST /api/v1/financial-status`
- `GET /api/v1/financial-status/<id>`
- `PUT /api/v1/financial-status/<id>`
- `DELETE /api/v1/financial-status/<id>`
- `GET /api/v1/financial-status/lookups`
- `GET /api/v1/financial-status/mappings`
- `POST /api/v1/financial-status/mappings`
- `PATCH /api/v1/financial-status/asset-classes/<id>/status`
- `GET /api/v1/prompts`
- `POST /api/v1/prompts`
- `PUT / PATCH /api/v1/prompts/<id>`
- `DELETE /api/v1/prompts/<id>`
