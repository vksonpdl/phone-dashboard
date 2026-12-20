# Implementation Plan: Prompts Section Creation Modal

**Branch**: `045-prompts-creation-modal` | **Date**: 2026-12-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/045-prompts-creation-modal/spec.md`

## Summary

Move the inline "Add New Prompt" form (`#prompts-add-form`) out of `#tab-prompts` into a responsive pop-up modal (`#prompts-add-modal`) triggered by `#prompts-open-add-modal-btn` (`+ Add New Prompt`) in the Prompts tab action bar, reusing the shared `.creation-modal-dialog` styling and `setupModalDialog(...)` lifecycle helper, with modal-local validation/error banners (`#prompts-modal-banner`) and post-save modal closure, banner confirmation on `#prompts-status-banner`, and dynamic `loadPrompts()` refresh.

## Technical Context

**Language/Version**: Vanilla JavaScript (ES6+), HTML5, CSS3 (Python 3.x `unittest` for UI verification)  
**Primary Dependencies**: Existing Finance Status Tracker SPA (`static/finance-status.html`, `static/finance-status.js`) — zero new dependencies  
**Storage**: N/A (reuses existing `/api/v1/prompts` PostgreSQL endpoint)  
**Testing**: Python `unittest` (`tests.test_finance_status_ui`, `tests.test_prompts`, `tests.test_finance_auth`)  
**Target Platform**: Desktop & mobile web browsers (Light and Dark themes)  
**Project Type**: Modular Flask web application (`app.py`, `modules/*.py`, `static/*`)  
**Performance Goals**: Instantaneous (<16ms) modal open/dismiss transitions  
**Constraints**: Zero new dependencies (Constitution IV); reuse `.creation-modal-dialog` and `setupModalDialog(...)`; preserve `requestConfirmation`, `X-CSRFToken`, session auth, and `setBanner`/`clearBanner` safety (Constitution VIII, XI, XIII)  
**Scale/Scope**: Frontend-only refactor across `static/finance-status.html`, `static/finance-status.js`, and `tests/test_finance_status_ui.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **II. Lightweight Vanilla Frontend**: PASS — Plain HTML, CSS, and vanilla JS reusing `.modal-backdrop`, `.creation-modal-dialog`, and `setupModalDialog`.
- **IV. Minimalist Dependency Policy**: PASS — Zero new libraries.
- **V. Simplicity & Maintainability**: PASS — Reuses `setupModalDialog(...)` directly without duplicating modal logic.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — `requestConfirmation(...)` remains wired to `#prompts-add-form` and renders above `#prompts-add-modal`.
- **XI. Dashboard Access-Control Classification Check**: PASS — `Login Required: Yes` inherited from `/finance` and `/api/v1/prompts`.
- **XIII. API Versioning Standard**: PASS — Preserves `/api/v1/prompts`.

## Project Structure

### Documentation (this feature)

```text
specs/045-prompts-creation-modal/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── prompts-creation-modal-ui.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
static/
├── finance-status.html      # Action-bar "+ Add New Prompt" button + #prompts-add-modal dialog
└── finance-status.js        # setupModalDialog wiring for #prompts-add-modal, modal banner, post-save refresh

tests/
└── test_finance_status_ui.py # UI assertions for Prompts modal trigger, dialog, dismissal, and wiring
```

**Structure Decision**: Frontend-only update reusing `.creation-modal-dialog` in `static/finance-status.css` and `setupModalDialog(...)` in `static/finance-status.js`.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
