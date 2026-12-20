# Implementation Plan: Config Mapping & Summary Updater Creation Modals

**Branch**: `044-finance-creation-modals` | **Date**: 2026-12-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/044-finance-creation-modals/spec.md`

## Summary

Refactor the inline "Add New Record" form (`#updater-add-form`) on the Finance Summary Updater tab (`#tab-add`) and the inline "Add Asset Class / Type (One-to-Many)" form (`#config-add-form`) on the Config Mapping tab (`#tab-config`) into responsive pop-up modals (`#updater-add-modal` and `#config-add-modal`) triggered by action-bar buttons (`#updater-open-add-modal-btn` and `#config-open-add-modal-btn`), matching the Add Gold Purchase modal (`#gold-add-modal`) pattern, with shared dismissal/reset behavior and zero backend API changes.

## Technical Context

**Language/Version**: Vanilla JavaScript (ES6+), HTML5, CSS3 (Python 3.x `unittest` for UI verification)  
**Primary Dependencies**: Existing Finance Status Tracker SPA (`static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`) — zero new dependencies  
**Storage**: N/A (reuses existing `/api/v1/financial-status` and `/api/v1/financial-status/mappings` PostgreSQL endpoints)  
**Testing**: Python `unittest` (`tests.test_finance_status_ui`, `tests.test_finance_auth`)  
**Target Platform**: Desktop & mobile web browsers (Light and Dark themes)  
**Project Type**: Modular Flask web application (`app.py`, `modules/*.py`, `static/*`)  
**Performance Goals**: Instantaneous (<16ms) modal open/dismiss transitions  
**Constraints**: Zero new dependencies (Constitution IV); no duplicated modal wiring logic; preserve `requestConfirmation`, `X-CSRFToken`, session auth, and `setBanner`/`clearBanner` safety (Constitution VIII, XI, XIII)  
**Scale/Scope**: Frontend-only refactor across `static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`, and `tests/test_finance_status_ui.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **II. Lightweight Vanilla Frontend**: PASS — Plain HTML, CSS, and vanilla JS reusing `.modal-backdrop` and `.modal-dialog.card`.
- **IV. Minimalist Dependency Policy**: PASS — Zero new libraries.
- **V. Simplicity & Maintainability**: PASS — Extracts a shared modal-wiring helper in `static/finance-status.js` instead of duplicating open/close/Escape/backdrop listeners.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — `#updater-confirm-modal` sits at `z-index: 1100` above all creation modals.
- **XI. Dashboard Access-Control Classification Check**: PASS — `Login Required: Yes` inherited from `/finance` and `/api/v1/financial-status*`.
- **XIII. API Versioning Standard**: PASS — Preserves `/api/v1/financial-status` and `/api/v1/financial-status/mappings`.

## Project Structure

### Documentation (this feature)

```text
specs/044-finance-creation-modals/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── finance-creation-modals-ui.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
static/
├── finance-status.html      # Action-bar buttons + #updater-add-modal and #config-add-modal dialogs
├── finance-status.css       # Shared .finance-modal-dialog sizing & responsive styling
└── finance-status.js        # Shared modal lifecycle helper, form/banner reset, post-save close & refresh

tests/
└── test_finance_status_ui.py # UI assertions for action buttons, modals, dismissal controls, and banner helpers
```

**Structure Decision**: Frontend-only update within `static/` and `tests/test_finance_status_ui.py`, reusing existing `.modal-backdrop` and `.modal-dialog.card` styles.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
