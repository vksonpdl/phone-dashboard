# Implementation Plan: Add Retirement Fund Type

**Branch**: `016-add-retirement-fund-type` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/016-add-retirement-fund-type/spec.md)

**Input**: Feature specification from `/specs/016-add-retirement-fund-type/spec.md`

## Summary

Add `Retirement Fund` as a canonical `Type of Fund` across the Financial Status API and Finance Status Tracker SPA by appending `"Retirement Fund"` to `TYPE_OF_FUND_SEEDS` in `modules/financial_status.py` (which seeds idempotently via `ON CONFLICT (name) DO NOTHING` on first database access), assigning a dedicated color in `FUND_COLORS` inside `static/finance-status.js`, adding unit test coverage in `tests/test_financial_status.py`, and updating `docs/features.md`.

## Technical Context

**Language/Version**: Python 3.11+ (Flask backend), Vanilla ES6+ JavaScript / HTML5 / CSS3 (frontend)  
**Primary Dependencies**: Flask, `psycopg`, standard library (`unittest`)  
**Storage**: PostgreSQL (`type_of_fund`, `asset_class_type`, `financial_status` tables)  
**Testing**: `python -m unittest discover -s tests`  
**Target Platform**: Android (Termux) & Desktop (Windows/Linux/macOS) local web dashboard  
**Project Type**: Single-repo Flask web application + SPA  
**Performance Goals**: Instant lookup/render; zero extra DB round-trips beyond existing lazy schema initialization  
**Constraints**: Zero external frontend libraries (Constitution Principle II); documentation synchronized in the same change (Constitution Principle VI)  
**Scale/Scope**: Single-user personal finance dashboard; 6 `type_of_fund` values

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — changes stay isolated inside `modules/financial_status.py`, `static/finance-status.js`, `tests/test_financial_status.py`, and `docs/features.md`.
- **II. Zero-Dependency Frontend**: Pass — uses only vanilla JS color mapping (`FUND_COLORS`) and existing lookup-driven dropdowns/charts.
- **III. Defensive System Access**: Pass — no new system/OS calls.
- **IV. Configuration Hygiene**: Pass — no new environment variables or secrets.
- **V. Verification & Simplicity**: Pass — minimal seed + color + test update; no unnecessary migration script needed because `_ensure_schema` already seeds idempotently.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` will be updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/016-add-retirement-fund-type/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── retirement-fund-type.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
└── financial_status.py          # Add "Retirement Fund" to TYPE_OF_FUND_SEEDS

static/
└── finance-status.js            # Add "Retirement Fund" color to FUND_COLORS

tests/
└── test_financial_status.py     # Verify Retirement Fund lookup and POST/PUT acceptance

docs/
└── features.md                  # Update canonical Type of Fund list (6 fund types)
```

**Structure Decision**: Single-project layout matching the existing repository structure; no new modules or migration files are required because `_ensure_schema()` already inserts all `TYPE_OF_FUND_SEEDS` with `ON CONFLICT (name) DO NOTHING`.

## Complexity Tracking

No constitution violations.
