# Implementation Plan: API v1 Standardization, Header Polish & Dashboard Summary

**Branch**: `040-api-v1-ui-polish` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/040-api-v1-ui-polish/spec.md)

**Input**: Feature specification from `/specs/040-api-v1-ui-polish/spec.md`

## Summary

Standardize all backend API routes under `/api/v1/` (`system`, `wifi`, `torrents`, `telegram`, `alerts` alongside `financial-status` and `prompts`), update all frontend `fetch()` calls, background monitors (`battery_monitor.py`), tests, and `docs/api.md` (with a complete inventory table of method, `/api/v1/` path, `Public` vs `Secured` tier, and usage locations); add consistent `<emoji> | <Dashboard Name>` prefixes (`🖥️ | Patoli MotoHub` and `💰 | Finance Status Tracker`) across headers and the shared navigation bar; add a concise top-level summary strip to Patoli MotoHub matching Finance Status Tracker's summary cards; and amend `.specify/memory/constitution.md` (`1.7.0` -> `1.8.0`) to enforce `/api/v1/` versioning going forward.

## Technical Context

**Language/Version**: Python 3.x (Flask) + Vanilla HTML5/CSS3/JS

**Primary Dependencies**: `Flask`, `Flask-Login`, `Flask-WTF`

**Storage**: N/A

**Testing**: `python -m unittest` (`test_alerts`, `test_finance_auth`, `test_system_info`, `test_telegram_bot`, `test_prompts`, `test_system_monitor`, `test_battery_monitor`)

**Target Platform**: Android/Termux (`phone-dashboard`) and desktop/mobile browsers

**Constraints**: Preserve all access-control rules (`Public` vs `Secured` `@finance_auth_required`).

## Constitution Check

- **I–V. Modularity, Vanilla Frontend, Minimalism, Simplicity**: PASS.
- **VI. Documentation Synchronization**: PASS — `docs/api.md` and `docs/features.md` updated with complete `/api/v1/` inventory.
- **XI–XIII. Access Control, Shared Nav & API Versioning**: PASS — enforces `/api/v1/` standard across all routes.

## Project Structure

```text
.specify/memory/constitution.md   # Add Principle XIII (API Versioning Standard, v1.8.0)
modules/
├── alerts.py                     # /api/alerts -> /api/v1/alerts
├── battery_monitor.py            # Default ALERTS_API_URL -> /api/v1/alerts
├── system_info.py                # /api/system -> /api/v1/system
├── telegram_bot.py               # /api/telegram -> /api/v1/telegram
├── torrents.py                   # /api/torrents -> /api/v1/torrents (+ file URLs)
└── wifi.py                       # /api/wifi -> /api/v1/wifi
static/
├── index.html                    # 🖥️ | Patoli MotoHub header/nav, top summary cards, /api/v1/* fetch calls
├── style.css                     # .summary-cards / .summary-card styles matching finance-status.css
├── finance-status.html           # 💰 | Finance Status Tracker header/nav
└── login.html                    # 💰 | Finance Status Tracker title
tests/
├── test_alerts.py                # Update /api/alerts -> /api/v1/alerts + header/summary assertions
├── test_finance_auth.py          # Update /api/system & /api/alerts -> /api/v1/* + emoji nav assertions
├── test_system_info.py           # Update /api/system -> /api/v1/system
└── test_telegram_bot.py          # Update /api/telegram/status -> /api/v1/telegram/status
docs/
├── api.md                        # Complete /api/v1/ inventory with Public/Secured & usage locations
└── features.md                   # Update endpoint paths & Patoli MotoHub summary strip
```

## Complexity Tracking

No constitution violations.
