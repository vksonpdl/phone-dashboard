# Implementation Plan: Fund-to-Asset Mapping & Config Tab

**Branch**: `019-fund-asset-mapping-config` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/019-fund-asset-mapping-config/spec.md)

**Input**: Feature specification from `/specs/019-fund-asset-mapping-config/spec.md`

## Summary

Add database-backed `fund_asset_mapping` (seeded with the 16 allowed `(type_of_fund, asset_class_type)` pairs) and `asset_class_type.is_active` soft-delete flag in `modules/financial_status.py`; enforce mapping + active validation on `POST /api/v1/financial-status`; expose `GET /api/v1/financial-status/mappings`, `POST /api/v1/financial-status/mappings`, and `PATCH /api/v1/financial-status/asset-classes/<id>/status`; rename **Index / Summary** to **Summary**; add **"Allowed Type of Fund - Asset Class / Type mapping"** and period-filtered/disabling **Add New Record** logic in **Finance Summary Updater**; and add the **Config Mapping** tab in `static/finance-status.{html,css,js}`.

## Technical Context

**Language/Version**: Python 3.11+ (Flask backend), HTML5 / CSS3 / Vanilla ES6+ JavaScript (frontend)  
**Primary Dependencies**: Flask, `psycopg`, standard library (`unittest`)  
**Storage**: PostgreSQL (`type_of_fund`, `asset_class_type` with `is_active`, `fund_asset_mapping`, `financial_status`)  
**Testing**: `python -m unittest discover -s tests`  
**Target Platform**: Android (Termux) & Desktop browsers  
**Project Type**: Single-repo Flask web application + SPA  
**Performance Goals**: Single-query mapping retrieval and instant client-side dropdown filtering  
**Constraints**: Zero external frontend libraries (Constitution Principle II); documentation synchronized in same change (Constitution Principle VI)  
**Scale/Scope**: 6 `type_of_fund` values, 12+ `asset_class_type` values, 16+ mappings

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — backend mapping/validation stays in `modules/financial_status.py` and SPA UI stays in `static/finance-status.{html,css,js}`.
- **II. Zero-Dependency Frontend**: Pass — pure vanilla HTML/CSS/JS; no external libraries.
- **III. Defensive System Access**: Pass — no OS/system calls.
- **IV. Configuration Hygiene**: Pass — no new environment variables or secrets.
- **V. Verification & Simplicity**: Pass — idempotent schema migration (`ADD COLUMN IF NOT EXISTS` + `CREATE TABLE IF NOT EXISTS` + `ON CONFLICT DO NOTHING`), single source of truth from `/api/v1/financial-status/mappings`.
- **VI. Documentation Synchronization**: Pass — `docs/api.md`, `docs/features.md`, and `README.md` updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/019-fund-asset-mapping-config/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── fund-asset-mapping-config.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
└── financial_status.py          # Schema, 16 mapping seeds, POST validation, GET/POST mappings & PATCH asset status

static/
├── finance-status.html          # Rename Summary tab, add Allowed Mappings section, add Config Mapping tab
├── finance-status.css           # Styles for mapping badges/chips, checkbox grid, disabled Add state
└── finance-status.js            # Filtered Add dropdowns, Allowed Mappings display, Config Mapping CRUD/soft-delete

tests/
├── test_financial_status.py     # Unit tests for mapping seeds, POST validation, GET/POST mappings, soft-delete/reactivate
└── test_finance_status_ui.py    # UI tests for Summary rename, Allowed Mappings section, Config Mapping tab

docs/
├── api.md                       # Document new mapping & asset status endpoints
└── features.md                  # Document Summary rename, mapping validation, Updater filtering, Config Mapping tab
README.md                        # Update Summary / Config Mapping overview if applicable
```

**Structure Decision**: Extend the existing `modules/financial_status.py` Blueprint and `static/finance-status.{html,css,js}` SPA cleanly without introducing new Blueprints or dependencies.

## Complexity Tracking

No constitution violations.
