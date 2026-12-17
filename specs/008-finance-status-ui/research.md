# Research: Finance Status SPA UI

**Feature**: `008-finance-status-ui` | **Date**: 2026-12-17

## Decisions

### 1. Routing `/finance-status` via Auto-Discovered Blueprint
- **Decision**: Serve `static/finance-status.html` via a lightweight Blueprint in `modules/finance_status_ui.py` (`@bp.get("/finance-status")`).
- **Rationale**: `app.py` automatically discovers and registers every Blueprint in `modules/`. Using `modules/finance_status_ui.py` exposes `/finance-status` cleanly without modifying `app.py` or `/` (`static/index.html`).
- **Alternatives considered**:
  - Editing `app.py` directly: Rejected to keep `app.py` untouched per Constitution Principle I & V.

### 2. Vanilla HTML/CSS/JS SPA
- **Decision**: Build the SPA using `static/finance-status.html`, `static/finance-status.css`, and `static/finance-status.js` with zero external JS/CSS libraries or build steps.
- **Rationale**: Complies with Constitution Principles II (Lightweight Vanilla Frontend) and IV (Minimalist Dependency Policy), and matches `static/style.css` dark theme variables.
- **Alternatives considered**:
  - React/Vue/Vite: Rejected as unnecessary bloat violating Constitution Principles II & IV.

### 3. Progress Calculation Modeled on `Savings.xlsx` (`index` sheet)
- **Decision**: In **Index / Summary**, compare the selected `yearMonth` against the immediately preceding recorded `yearMonth` (sorted chronologically) to display `Current Status`, `Previous Month`, and `Monthly Progress (Δ)` at three levels: Overall Net Total, Fund-Type Subtotals, and Line-Item Breakdown.
- **Rationale**: Directly mirrors the `Current Status` + `Savings` (month-over-month change) structure in `DONOTCHECKIN/Savings.xlsx` (`index` sheet).
- **Alternatives considered**:
  - Showing only raw snapshot rows without deltas: Rejected because it omits the progress metrics requested by the user.
