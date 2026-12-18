# Implementation Plan: Theme Toggle Consistency & Alerts Header Rename

**Branch**: `028-theme-toggle-alerts-header` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/028-theme-toggle-alerts-header/spec.md)
**Input**: Feature specification from `specs/028-theme-toggle-alerts-header/spec.md`

## Summary

Align the Dark/Light mode toggle button in **Finance Status Tracker** (`static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`) with the design, header placement, `"🌙 Dark"` / `"☀️ Light"` label/icon format, and `localStorage` synchronization of **Patoli MotoHub-dashboard** (`static/index.html`, `static/style.css`), and rename the **Alerts** tab timestamp column header in `static/index.html` from `Created At` (`CREATED AT`) to `Generated At` (`GENERATED AT`).

## Technical Context

**Language/Version**: Vanilla HTML5, CSS3, ES2020 JavaScript + Python `unittest`
**Primary Dependencies**: None (zero-dependency frontend)
**Storage**: Browser `localStorage` (`motohub-theme` / `financeStatusTheme`)
**Testing**: `unittest` (`tests/test_finance_status_ui.py`, `tests/test_alerts.py`)
**Target Platform**: Modern desktop & mobile browsers
**Project Type**: Frontend UI refinement
**Performance Goals**: Instant theme toggle & chart re-render
**Constraints**: Zero frontend build tools/frameworks (Principle II); preserve existing print-hide rules and sorting behavior
**Scale/Scope**: 4 static files + existing UI unit tests + docs check

## Constitution Check

- **I. Modular Blueprint Architecture**: N/A — frontend static files only.
- **II. Lightweight Vanilla Frontend**: Pass — plain HTML/CSS/JS edits only.
- **III. Robust Error Resilience & Fallbacks**: Pass — safe `localStorage` try/catch fallback preserved.
- **IV. Minimalist Dependency Policy**: Pass — zero new dependencies.
- **V. Simplicity & Maintainability**: Pass — minimal targeted edits.
- **VI. Documentation Synchronization**: Pass — review `docs/features.md` and update if needed.
- **VII. Telegram Feature Gating**: N/A.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: N/A — theme toggle and column header label do not modify persisted records.

## Project Structure

### Documentation (this feature)

```text
specs/028-theme-toggle-alerts-header/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
static/
├── finance-status.html  # Updated: header #theme-toggle-btn text & title matching index.html
├── finance-status.css   # Updated: align .theme-toggle-btn styling with index.html .btn
├── finance-status.js    # Updated: "🌙 Dark" / "☀️ Light" toggle label & motohub-theme sync
└── index.html           # Updated: Alerts tab column label "Generated At" (renders GENERATED AT)

tests/
├── test_finance_status_ui.py  # Updated/verified: assert consistent toggle button & behavior
└── test_alerts.py             # Updated/verified: assert "Generated At" header in Alerts tab
```
