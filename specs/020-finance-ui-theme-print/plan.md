# Implementation Plan: Finance UI Table, Theme Toggle & Print

**Branch**: `020-finance-ui-theme-print` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/020-finance-ui-theme-print/spec.md)

**Input**: Feature specification from `/specs/020-finance-ui-theme-print/spec.md`

## Summary

Enhance the Finance Status Tracker SPA (`static/finance-status.{html,css,js}`) with:
1. A clean tabular layout for **"Allowed Type of Fund - Asset Class / Type mapping"** in **Finance Summary Updater** (visual-only refactor preserving existing data fetching and filtering logic).
2. A **Dark Mode / Light Mode** toggle (`#theme-toggle-btn`) in the header using CSS custom properties (`html[data-theme="light"]`), smooth transitions, SVG theme-aware chart variables, and `localStorage` persistence.
3. A **Print** button (`.btn-print`) positioned immediately to the left of **Refresh** on all three tabs (**Summary**, **Finance Summary Updater**, **Config Mapping**) invoking `window.print()` with `@media print` rules for clean, high-contrast PDF output.

## Technical Context

**Language/Version**: HTML5, CSS3, Vanilla ES6+ JavaScript (frontend); Python 3.11+ / Flask (`tests/test_finance_status_ui.py`)  
**Primary Dependencies**: Flask, standard library (`unittest`), zero external frontend libraries  
**Storage**: Browser `localStorage` (`financeStatusTheme`, optional with in-memory fallback)  
**Testing**: `python -m unittest discover -s tests`  
**Target Platform**: Android (Termux) & Desktop browsers  
**Project Type**: Single-repo Flask web application + SPA  
**Performance Goals**: Instant theme switching and print layout with zero extra network requests  
**Constraints**: Pure vanilla HTML/CSS/JS (Constitution Principle II); documentation synchronized in same change (Constitution Principle VI)  
**Scale/Scope**: Single-page dashboard with 3 tabs

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Architecture**: Pass — changes stay confined to `static/finance-status.{html,css,js}`, `tests/test_finance_status_ui.py`, and `docs/features.md`.
- **II. Zero-Dependency Frontend**: Pass — pure CSS variables, `localStorage`, and `window.print()` with `@media print`.
- **III. Defensive System Access**: Pass — no OS calls; `localStorage` wrapped in `try/catch`.
- **IV. Configuration Hygiene**: Pass — no new environment variables or secrets.
- **V. Verification & Simplicity**: Pass — one shared `.btn-print` class/listener across all 3 tabs and CSS variable theming across all surfaces & SVG charts.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` updated in the same change.

**Post-Design Re-Check**: All gates remain **PASS**.

## Project Structure

### Documentation (this feature)

```text
specs/020-finance-ui-theme-print/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── finance-ui-theme-print.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
static/
├── finance-status.html          # Tabular mapping markup, #theme-toggle-btn, and Print buttons left of Refresh on all 3 tabs
├── finance-status.css           # Light-theme CSS variables, smooth transitions, and @media print rules
└── finance-status.js            # Tabular renderAllowedMappingsSection(), theme toggle + localStorage, .btn-print handler

tests/
└── test_finance_status_ui.py    # Assert theme toggle, Print buttons on all 3 tabs, and tabular mapping markup

docs/
└── features.md                  # Document tabular mappings, Dark/Light mode toggle, and Print-to-PDF support
```

**Structure Decision**: Modify existing `static/finance-status.{html,css,js}`, `tests/test_finance_status_ui.py`, and `docs/features.md` in place.

## Complexity Tracking

No constitution violations.
