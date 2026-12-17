---

description: "Task list for Finance Status SPA UI implementation"
---

# Tasks: Finance Status SPA UI

**Input**: Design documents from `/specs/008-finance-status-ui/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-status-ui.md`, `quickstart.md`

**Tests**: Route test in `tests/test_finance_status_ui.py` to verify `GET /finance-status` serves the SPA cleanly.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Foundational

**Purpose**: Create the `/finance-status` Flask Blueprint route and SPA shell with client-side tab switching

- [X] T001 Create `modules/finance_status_ui.py` with `bp = Blueprint("finance_status_ui", __name__)` and `@bp.get("/finance-status")` serving `static/finance-status.html`
- [X] T002 [P] Create `static/finance-status.css` matching the dark theme variables (`--bg`, `--surface`, `--border`, `--text`, `--accent`, `--green`, `--amber`) with responsive cards, tables, tabs, and status banners
- [X] T003 [P] Create `static/finance-status.html` SPA shell with client-side tab navigation (`Index / Summary` and `Add Finance Summary`) and containers for both views
- [X] T004 [P] Create `tests/test_finance_status_ui.py` verifying `GET /finance-status` returns `200 OK` and contains both tab sections

**Checkpoint**: `/finance-status` route and SPA shell ready

---

## Phase 2: User Story 1 - Index / Summary Tab with Financial Metrics & Progress (Priority: P1) 🎯 MVP

**Goal**: Fetch `GET /api/v1/financial-status` and render Net Total, `Type of Fund` subtotals, month-over-month progress (`Current Status` and `Savings`/delta), and detailed line-item breakdown with period selector

**Independent Test**: Opening `/finance-status` renders live summary cards, fund-type progress, and line-item breakdown; single-month data shows `"N/A"` for delta; empty data shows empty-state prompt

- [X] T005 [US1] Implement `GET /api/v1/financial-status` fetch, `yearMonth` descending grouping, and period selector in `static/finance-status.js`
- [X] T006 [US1] Implement Net Total, `Type of Fund` subtotals, month-over-month progress (`currentTotal`, `previousTotal`, `delta`), and line-item breakdown table rendering (with `"N/A"` single-month fallback, empty state, and `503`/error retry banner) in `static/finance-status.js`

**Checkpoint**: Index / Summary tab is complete and independently testable (MVP)

---

## Phase 3: User Story 2 - Add Finance Summary Tab with Dynamic Lookup Dropdowns (Priority: P2)

**Goal**: Populate `Type of Fund` and `Asset Class/Type` dropdowns from `GET /api/v1/financial-status/lookups`, support multi-row batch composition, invoke `POST /api/v1/financial-status`, display clear API status feedback, and refresh Index / Summary on success

**Independent Test**: Switching to **Add Finance Summary** populates both dropdowns from `/api/v1/financial-status/lookups`; submitting valid rows shows `201` success and updates Index / Summary; `400`/`409`/`503` errors display clearly while preserving form rows

- [X] T007 [US2] Implement `GET /api/v1/financial-status/lookups` fetch to populate `typeOfFund` and `assetClassType` `<select>` dropdowns and multi-row add/remove row builder in `static/finance-status.js`
- [X] T008 [US2] Implement `POST /api/v1/financial-status` batch submission, status banner (`201` success count or `400`/`409`/`503` error preserving inputs), and automatic Index / Summary refresh on success in `static/finance-status.js`

**Checkpoint**: Both SPA tabs are complete and synchronized without page reloads

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Synchronize project documentation per Constitution Principle VI and validate

- [X] T009 [P] Update `README.md` and `docs/features.md` with `/finance-status` SPA overview (Index / Summary progress view & Add Finance Summary batch form)
- [X] T010 [P] Update `docs/api.md` and `docs/contributing.md` with `GET /finance-status`, `modules/finance_status_ui.py`, `static/finance-status.{html,css,js}`, and `tests/test_finance_status_ui.py`
- [ ] T011 Run `python -m unittest discover -s tests` and validate against `specs/008-finance-status-ui/quickstart.md`
