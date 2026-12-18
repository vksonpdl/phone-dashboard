# Implementation Plan: Alerts Management

**Branch**: `027-alerts-management` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/027-alerts-management/spec.md)
**Input**: Feature specification from `specs/027-alerts-management/spec.md`

## Summary

Introduce an end-to-end **Alerts** management feature across PostgreSQL (`alerts` table), Flask REST API (`modules/alerts.py`), and the **Patoli MotoHub-dashboard** UI (`static/index.html`, `static/style.css`):
- **Database (`alerts`)**: Lazy-initialized PostgreSQL table with `id BIGSERIAL PRIMARY KEY`, `alert_type VARCHAR(10) NOT NULL CHECK (alert_type IN ('INFO', 'WARN', 'ERROR'))`, `alert_message TEXT NOT NULL`, and `created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP`.
- **REST API (`modules/alerts.py`)**: Blueprint at `/api/alerts` supporting `GET /api/alerts` (server-side sorting on `created_at`, `alert_type`, `alert_message`, default `created_at desc`, and pagination `page`, `page_size`/`limit` returning `alerts`, `total_count`, `page`, `page_size`, `total_pages`), `POST /api/alerts`, `DELETE /api/alerts/<id>`, and `DELETE /api/alerts`, protected by session/API-key auth middleware.
- **UI (`static/index.html`, `static/style.css`)**: New **Alerts** tab in **Patoli MotoHub-dashboard** with Dark Mode / Light Mode toggle, 3-column sortable table (`Alert Type`, `Created At`, `Message`) with sort indicators and page-1 reset, pagination controls (`Previous`, `Next`, `Page X of Y`, total count, selectable page size `10`/`25`/`50`), color-coded `INFO`/`WARN`/`ERROR` badges, preserved multi-line messages, empty state, and **Delete** / **Clear All** controls gated by **Confirm / Cancel** popups (Constitution Principle VIII).

## Technical Context

**Language/Version**: Python 3.x (Flask + psycopg) + Vanilla HTML/CSS/JS
**Primary Dependencies**: Flask, `psycopg` (reusing `modules.financial_status._open_connection()` and lazy schema pattern from `modules/prompts.py`), standard library (`threading`, `math`, `hmac`)
**Storage**: PostgreSQL (`alerts` table, lazily initialized via `CREATE TABLE IF NOT EXISTS alerts ...`)
**Testing**: `unittest` (`tests/test_alerts.py`) with Flask test client and mocked PostgreSQL cursor/connection
**Target Platform**: Android/Termux and Linux/Windows hosts
**Project Type**: Full-stack modular Flask Blueprint + Vanilla JS/CSS UI tab
**Performance Goals**: Server-side `LIMIT`/`OFFSET` pagination and indexed `created_at DESC` sorting
**Constraints**: Zero frontend build tools/frameworks (Principle II); mandatory confirmation popups for Delete & Clear All (Principle VIII); graceful `503` when DB unavailable (Principle III)
**Scale/Scope**: Single PostgreSQL table (`alerts`) and one new UI tab in `static/index.html`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: Pass — new standalone Blueprint `modules/alerts.py` auto-discovered by `app.py`.
- **II. Lightweight Vanilla Frontend**: Pass — implemented in `static/index.html` and `static/style.css` using plain HTML/CSS/JS.
- **III. Robust Error Resilience & Fallbacks**: Pass — lazy DB initialization and `503 Service Unavailable` fallback when PostgreSQL is unavailable; clean validation (`400`) and not-found (`404`) errors.
- **IV. Minimalist Dependency Policy**: Pass — reuses existing Flask and `psycopg` connection helpers from `modules/financial_status.py`.
- **V. Simplicity & Maintainability**: Pass — parameterized SQL with strict column/direction allowlists for sorting; clean vanilla JS state management.
- **VI. Documentation Synchronization**: Pass — `docs/features.md`, `docs/api.md`, and `docs/contributing.md` updated in the same change set.
- **VII. Telegram Feature Gating**: N/A — feature does not use Telegram.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: Pass — both row **Delete** and **Clear All** buttons display a modal confirmation popup with **Confirm** and **Cancel** buttons before sending `DELETE` requests.

## Project Structure

### Documentation (this feature)

```text
specs/027-alerts-management/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── alerts-api.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
modules/
└── alerts.py            # New: Flask Blueprint (/api/alerts), lazy schema init, auth guard, validation, sorting & pagination

static/
├── index.html           # Updated: Alerts tab, Dark/Light mode toggle, table, sorting, pagination, confirmation modal
└── style.css            # Updated: Light-mode CSS variables, severity badges (INFO/WARN/ERROR), pagination, confirmation modal

tests/
└── test_alerts.py       # New: unit tests for GET/POST/DELETE endpoints, sorting/pagination, validation, auth, and UI markup
```

**Structure Decision**: Implement `/api/alerts` in `modules/alerts.py` following `modules/prompts.py` (reusing `modules.financial_status._open_connection()`), and add the **Alerts** tab + theme toggle + confirmation modal directly in `static/index.html` and `static/style.css`.
