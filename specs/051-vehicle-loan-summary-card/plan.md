# Implementation Plan: Vehicle Loan Summary Card Layout

**Branch**: `051-vehicle-loan-summary-card` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/051-vehicle-loan-summary-card/spec.md`

## Summary

Replace the raw `<table>` inside `#tab-vehicle-loan` in `static/finance-status.html` with the exact `.card.gold-scheme-card`, `.gold-scheme-header`, `.gold-scheme-actions`, `.gold-scheme-grid`, `.gold-scheme-field`, `.gold-field-label`, and `.gold-field-val` component structure used by Gold Purchase's Scheme Summary, moving `#vehicle-loan-edit-btn` ("Edit") into `.gold-scheme-actions` while preserving all 10 field IDs, modal editing, Fernet decryption, CSRF/session auth, and zero Delete controls.

## Technical Context

**Language/Version**: HTML5, CSS3, Vanilla JS (Python 3.x `unittest` for UI verification)  
**Primary Dependencies**: Existing `.gold-scheme-*` / `.gold-field-*` classes in `static/finance-status.css` — zero new dependencies  
**Storage**: N/A (reuses `/api/v1/finance/vehicle-loan` & `vehicle_loan_details`)  
**Testing**: Python `unittest` (`tests.test_finance_status_ui`, `tests.test_vehicle_loan`)  
**Target Platform**: Desktop & mobile web browsers (Light and Dark themes)  
**Project Type**: Modular Flask web application (`static/finance-status.html`, `tests/test_finance_status_ui.py`)  
**Performance Goals**: Zero extra CSS/JS overhead  
**Constraints**: Zero CSS duplication (reuses existing `.gold-scheme-*` classes); preserve all 10 field IDs and edit-only rule  
**Scale/Scope**: Touches `static/finance-status.html` and `tests/test_finance_status_ui.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **II. Lightweight Vanilla Frontend**: PASS — Reuses existing `.gold-scheme-card` / `.gold-scheme-grid` classes.
- **V. Simplicity & Maintainability**: PASS — Zero duplicated CSS or JS.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — Modal save confirmation unchanged.
- **XI. Dashboard Access-Control Classification Check**: PASS — `Login Required: Yes` preserved.

## Project Structure

### Documentation (this feature)

```text
specs/051-vehicle-loan-summary-card/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── vehicle-loan-card-ui.md
└── tasks.md
```

### Source Code (repository root)

```text
static/
└── finance-status.html      # Refactor #tab-vehicle-loan from <table> to .card.gold-scheme-card / .gold-scheme-grid

tests/
└── test_finance_status_ui.py # Assert .gold-scheme-card/.gold-scheme-grid usage and absence of <table> in #tab-vehicle-loan
```

**Structure Decision**: Pure HTML structure alignment in `static/finance-status.html` reusing `static/finance-status.css` and existing JS bindings in `static/finance-status.js`.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
