# Implementation Plan: Finance Tracker Reusable Prompts Tab

**Branch**: `023-finance-prompts-tab` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/023-finance-prompts-tab/spec.md)

**Input**: Feature specification from `/specs/023-finance-prompts-tab/spec.md`

## Summary

Add a dedicated `modules/prompts.py` Flask Blueprint (`/api/v1/prompts`) backed by a PostgreSQL `prompts` table (`id`, unique non-null `title`, `prompt_text`, `created_at`, `updated_at`), exposing `GET`, `POST`, `PUT`/`PATCH`, and `DELETE` endpoints with non-empty and unique-title validation; and add a **Prompts** tab to `static/finance-status.{html,css,js}` supporting multi-line `<textarea>` authoring/editing, `white-space: pre-wrap` display, one-click **Copy**, Dark/Light mode & `@media print` styling, and **Confirm / Cancel** confirmation popups before Insert, Update, and Delete mutations.

## Technical Context

**Language/Version**: Python 3.11+ (Flask backend), HTML5 / CSS3 / Vanilla ES6+ JavaScript (frontend)  
**Primary Dependencies**: Flask, `psycopg`, standard library (`unittest`)  
**Storage**: PostgreSQL (`prompts` table)  
**Testing**: `python -m unittest discover -s tests`  
**Target Platform**: Android (Termux) & Desktop browsers  
**Project Type**: Single-repo Flask web application + SPA  
**Performance Goals**: Instant prompt listing, copy, and CRUD updates  
**Constraints**: Zero external frontend libraries (Constitution Principle II); documentation synchronized in same change (Constitution Principle VI)  
**Scale/Scope**: Personal library of reusable multi-line prompts

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — `modules/prompts.py` is a standalone Blueprint auto-discovered by `app.py`, reusing PostgreSQL connection helpers from `modules/financial_status.py`.
- **II. Zero-Dependency Frontend**: Pass — pure vanilla HTML/CSS/JS; reuses existing `requestConfirmation()` modal.
- **III. Defensive System Access**: Pass — lazy DB schema initialization with `503` fallback when DB is unavailable.
- **IV. Configuration Hygiene**: Pass — reuses existing PostgreSQL environment variables.
- **V. Verification & Simplicity**: Pass — clean single-table CRUD and shared confirmation modal.
- **VI. Documentation Synchronization**: Pass — `docs/api.md`, `docs/features.md`, `docs/contributing.md`, and `README.md` updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/023-finance-prompts-tab/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── prompts-api-ui.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
└── prompts.py                   # Blueprint /api/v1/prompts + prompts table lazy schema & CRUD

static/
├── finance-status.html          # Add Prompts tab button & #tab-prompts panel (Print/Refresh, form, list)
├── finance-status.css           # Styles for .prompt-card, .prompt-body (pre-wrap), textarea, and print rules
└── finance-status.js            # Load, Copy, Insert, Edit/Update, Delete with requestConfirmation() popups

tests/
├── test_prompts.py              # Unit tests for prompts CRUD, unique title on insert/update, empty validation, 404/503
└── test_finance_status_ui.py    # Assert Prompts tab, form, textarea, list, and Print button in /finance-status

docs/
├── api.md                       # Document /api/v1/prompts endpoints
├── features.md                  # Document Prompts tab & PostgreSQL prompts store
└── contributing.md              # Add modules/prompts.py to repository layout
README.md                        # Note Prompts tab in Finance Status Tracker overview
```

**Structure Decision**: Isolate prompt persistence and REST endpoints in `modules/prompts.py` (auto-discovered by `app.py`) and integrate the UI into the existing `static/finance-status.{html,css,js}` SPA.

## Complexity Tracking

No constitution violations.
