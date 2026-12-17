---

description: "Task list for Sort All Columns in Finance Tables implementation"
---

# Tasks: Sort All Columns in Finance Tables

**Input**: Design documents from `/specs/013-finance-table-all-sorting/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-table-all-sorting.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Sortable Text & Numeric Columns in Both Tables (Priority: P1) 🎯 MVP

**Goal**: Make every column in **Fund-Type Progress** and **Asset Class Breakdown** sortable (text columns `A → Z` / `Z → A`, numeric columns desc/asc) with pinned **Total** rows

**Independent Test**: Clicking any header in either table sorts rows accurately with a `▲`/`▼` indicator while **Total** rows stay pinned in `<tfoot>`

- [X] T001 [US1] Add `class="sortable"`, `data-table`, `data-sort`, and `<span class="sort-ind"></span>` to `Type of Fund` in **Fund-Type Progress** (`data-sort="fund"`) and `Type of Fund` (`data-sort="typeOfFund"`) + `Asset Class / Type` (`data-sort="assetClassType"`) in **Asset Class Breakdown** in `static/finance-status.html`
- [X] T002 [US1] Extend `sortRows()` for case-insensitive string comparison (`localeCompare`) and update header click handler to default text columns (`fund`, `typeOfFund`, `assetClassType`) to `"asc"` and numeric columns to `"desc"` in `static/finance-status.js`

---

## Phase 2: Polish & Documentation Synchronization

**Purpose**: Update tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T003 [P] Extend `tests/test_finance_status_ui.py` to assert `data-sort="fund"`, `data-sort="typeOfFund"`, and `data-sort="assetClassType"` are present in `GET /finance-status`
- [X] T004 [P] Update `docs/features.md` to note sorting across all columns in both **Fund-Type Progress** and **Asset Class Breakdown**
- [ ] T005 Run `python -m unittest discover -s tests` and validate against `specs/013-finance-table-all-sorting/quickstart.md`
