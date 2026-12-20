# Research: API v1 Standardization, Header Polish & Dashboard Summary

## 1. Blueprint `/api/v1/` Standardization Audit
- **Decision**: Migrate all 5 unversioned blueprints to `/api/v1/`:
  - `modules/system_info.py`: `/api/system` -> `/api/v1/system`
  - `modules/wifi.py`: `/api/wifi` -> `/api/v1/wifi`
  - `modules/torrents.py`: `/api/torrents` -> `/api/v1/torrents` (and file download `url` builder updated to `/api/v1/torrents/<id>/files/<idx>`)
  - `modules/telegram_bot.py`: `/api/telegram` -> `/api/v1/telegram` (`/api/v1/telegram/status`)
  - `modules/alerts.py`: `/api/alerts` -> `/api/v1/alerts`
  - `modules/battery_monitor.py`: default `ALERTS_API_URL` updated to `http://127.0.0.1:8080/api/v1/alerts`
- **Rationale**: `modules/financial_status.py` (`/api/v1/financial-status`) and `modules/prompts.py` (`/api/v1/prompts`) already use `/api/v1/`. Standardizing the remaining 5 blueprints unifies 100% of APIs under `/api/v1/` with zero unversioned endpoints left.

## 2. UI Enhancements (Header Emojis & Summary Strip)
- **Decision**:
  - Prefix both dashboard titles/headers and shared navigation links with `<emoji> | <Dashboard Name>`: `🖥️ | Patoli MotoHub` and `💰 | Finance Status Tracker` (updating `static/index.html`, `static/finance-status.html`, and `static/login.html`).
  - Add a compact 4-card `.summary-cards` strip (`#moto-summary-cards`) below `<header>` in `static/index.html` matching Finance Status Tracker's `.cards` grid: **Server Status** (`Online`), **CPU & RAM**, **Battery**, and **Triggered Alerts** (fetched from `/api/v1/alerts?page=1&page_size=1` with `--` fallback).
- **Rationale**: Gives operators an immediate at-a-glance health overview across all tabs and keeps visual branding consistent across both dashboards.

## 3. Constitution API Versioning Standard
- **Decision**: Amend `.specify/memory/constitution.md` (`1.7.0` -> `1.8.0`) to add **Principle XIII: API Versioning Standard**, mandating `/api/v1/...` URL versioning for all current and future APIs and requiring `docs/api.md` inventory updates (`Public` vs `Secured` + usage locations) whenever endpoints are added.
