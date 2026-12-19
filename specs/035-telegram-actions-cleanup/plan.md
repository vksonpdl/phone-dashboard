# Implementation Plan: Telegram Actions Tab & Cloudflared Cleanup

**Branch**: `035-telegram-actions-cleanup` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/035-telegram-actions-cleanup/spec.md)

**Input**: Feature specification from `/specs/035-telegram-actions-cleanup/spec.md`

## Summary

Remove all `cloudflared` tunnel management code (`modules/cloudflared_tunnel.py`), Telegram commands/buttons (`Start cloudflared`, `Stop cloudflared`), background timers, associated `WARN` alerts, `Configured Alert Rules` row, and doc/test references; add a new **Telegram Actions** reference tab to Patoli MotoHub-dashboard (`static/index.html`) documenting all active Bot Commands / Interactive Actions and Automated Outbound Alerts & Notifications with Light/Dark Mode support; and codify the **Telegram Actions Tab Synchronization** rule in `.specify/memory/constitution.md`, `README.md`, `docs/`, code comments, and the tab UI itself.

## Technical Context

**Language/Version**: Python 3.x (backend), Vanilla HTML5/CSS3/JS (frontend)

**Primary Dependencies**: Flask (WSGI web server), `pyTelegramBotAPI` (`telebot`), `unittest` (stdlib)

**Storage**: N/A for this feature (read-only UI reference tab; existing PostgreSQL `alerts` table unchanged)

**Testing**: `python -m unittest` (`tests/test_alerts.py`, `tests/test_telegram_bot.py`, `tests/test_system_monitor.py`)

**Target Platform**: Android/Termux (`phone-dashboard`) and local Windows/Linux dev environments

**Project Type**: Modular Flask web application with vanilla static frontend

**Performance Goals**: Zero additional backend overhead; static tab renders instantaneously on click

**Constraints**: Must adhere to Vanilla Frontend (Principle II), Telegram Feature Gating (Principle VII), and Documentation Synchronization (Principle VI)

**Scale/Scope**: Cleanup across ~8 files + new UI tab in `static/index.html` + constitution/docs updates

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: PASS — removes unused `modules/cloudflared_tunnel.py` without disturbing blueprint auto-discovery.
- **II. Lightweight Vanilla Frontend**: PASS — new **Telegram Actions** tab uses plain HTML and existing CSS classes/variables in `static/index.html` and `static/style.css`.
- **III. Robust Error Resilience & Fallbacks**: PASS — no fragile external calls added; removes `cloudflared` subprocess dependency.
- **IV. Minimalist Dependency Policy**: PASS — zero new dependencies.
- **V. Simplicity & Maintainability**: PASS — read-only tab reuses existing `.card`, `.table-scroll`, `.rules-table`, and `.alert-badge` styles.
- **VI. Documentation Synchronization**: PASS — directly strengthens and extends documentation sync with a new Telegram Actions synchronization rule.
- **VII. Telegram Feature Gating**: PASS — **Telegram Actions** tab explicitly documents `TELGRAM_BOT_ENABLE` and `ALLOWED_USER_ID` gating.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — **Telegram Actions** tab is read-only (no data-modifying buttons).
- **IX. Dual-Channel Alerting & Fault Isolation**: PASS — removes only the obsolete `cloudflared` alert rule; existing dual-channel alerts remain intact and documented.

## Project Structure

### Documentation (this feature)

```text
specs/035-telegram-actions-cleanup/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── ui-telegram-actions.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
.specify/memory/constitution.md   # Add Telegram Actions Tab Synchronization rule (v1.5.0)
modules/
├── cloudflared_tunnel.py         # DELETE
└── telegram_bot.py               # Remove cloudflared handlers/keyboard/helpers; add sync rule comment
static/
├── index.html                    # Remove Cloudflared rule row; add Telegram Actions nav tab & panel
└── style.css                     # Optional minor styles for Telegram Actions note/code tags (if needed)
docs/
├── features.md                   # Remove cloudflared bullets; document Telegram Actions tab & sync rule
└── contributing.md               # Remove cloudflared_tunnel.py entry; note Telegram Actions sync rule
README.md                         # Document Telegram Actions tab & sync rule
tests/
├── test_cloudflared_tunnel.py    # DELETE
├── test_alerts.py                # Remove Cloudflared rule assertion; add Telegram Actions tab assertions
├── test_telegram_bot.py          # Assert cloudflared buttons/handlers absent
└── test_system_monitor.py        # Replace mock process name "cloudflared" with generic process name
```

**Structure Decision**: Existing single-repository modular Flask layout (`modules/`, `static/`, `tests/`, `docs/`, `.specify/memory/constitution.md`).

## Complexity Tracking

No constitution violations.
