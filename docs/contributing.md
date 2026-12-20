# Contributing & Governance Guide

Thank you for contributing to Phone Dashboard. All changes must follow the project's architecture conventions and the [Project Constitution](../.specify/memory/constitution.md).

## Repository Layout

```text
app.py                   # Flask entry point & Blueprint auto-discovery
modules/                 # Standalone Flask Blueprints (one domain per file)
├── system_info.py      # /api/v1/system
├── wifi.py             # /api/v1/wifi
├── torrents.py         # /api/v1/torrents
├── telegram_bot.py     # /api/v1/telegram + Telegram bot polling thread
├── torrent_notifier.py # Completed-torrent Telegram notification monitor
├── db_backup.py        # PostgreSQL pg_dump & ZIP backup helper for Telegram DB Backup
├── financial_status.py # /api/v1/financial-status (PostgreSQL-backed)
├── alerts.py           # /api/v1/alerts (PostgreSQL-backed alerts management)
├── battery_monitor.py  # Low-battery WARN/ERROR alerts & mandatory auto-shutdown
├── system_monitor.py   # High-temp (>=45C) & CPU/RAM (>80%/90%) alerts & shutdown
├── prompts.py          # /api/v1/prompts (PostgreSQL-backed reusable prompts)
└── finance_status_ui.py # /finance-status SPA route
static/                 # Plain HTML, Vanilla CSS & JS frontends
├── index.html
├── style.css
├── finance-status.html
├── finance-status.css
└── finance-status.js
tests/                  # Unit tests (unittest)
├── test_system_info.py
├── test_financial_status.py
├── test_telegram_bot.py
├── test_finance_status_ui.py
└── test_migrations.py
docs/                   # Project documentation
├── features.md
├── api.md
└── contributing.md
README.md               # Entry-point overview, sequence flow, quickstart
```

## Blueprint Auto-Discovery

On startup, `app.py` scans `modules/` in sorted order:

1. Imports every `.py` file whose name does not start with `_`.
2. Checks whether the module defines a `bp` attribute (a `flask.Blueprint`).
3. Registers `mod.bp` automatically on the Flask app.

## Module Development Conventions

- **Self-contained Blueprints**: Place new backend domains in `modules/<feature>.py` with `bp = Blueprint("<feature>", __name__, url_prefix="/api/<feature>")`.
- **Lightweight Vanilla Frontend**: Keep UI changes in `static/index.html` and `static/style.css` without introducing heavy frontend build tools or frameworks.
- **Robust Error Resilience & Fallbacks**: Wrap OS/hardware calls (`getprop`, `dumpsys`, `/proc`, `/sys/class`, `transmission-remote`) in exception handling and return safe fallback defaults so the app remains functional outside Android.
- **Minimalist Dependencies & YAGNI**: Rely on the Python standard library and Flask; avoid adding third-party packages or speculative abstractions without explicit justification.
- **Telegram Actions Tab Synchronization**: Any addition, modification, or removal of Telegram bot commands, outbound alerts, or automated Telegram messages must also update the **Telegram Actions** tab in `static/index.html` in the same change.

## Running Tests & Verification

Run the unit test suite from the repository root (with required environment variables set if `telegram_bot.py` is imported):

```bash
python -m unittest discover -s tests
```

---

## Mandatory Documentation Synchronization Policy

Per **Core Principle VI (Documentation Synchronization)** in [`.specify/memory/constitution.md`](../.specify/memory/constitution.md) (v1.1.0), project documentation is a first-class artifact. **Every change**—including new features, bug fixes affecting behavior, configuration/environment changes, endpoint updates, or architectural changes—**must review existing documentation and update any affected files in the same change set.**

### Change-Review Checklist

Before completing any change, verify every item below:

- [ ] **Overview & Quickstart (`README.md`)**: Reviewed for changes to capabilities, request flow diagram, prerequisites, startup steps, or security guidance.
- [ ] **Features & Fallbacks (`docs/features.md`)**: Reviewed for new/modified user-facing behavior, UI interactions, or non-Android/restricted fallback behavior.
- [ ] **API & Configuration (`docs/api.md`)**: Reviewed for added/changed endpoints, response shapes, status codes, or environment variables.
- [ ] **Contributing & Workflow (`docs/contributing.md`)**: Reviewed for changes to repository layout, module conventions, or verification commands.
- [ ] **Tests & Accuracy**: Verified that documented commands, routes, and environment variables match the current codebase.
