---

description: "Task list for Finance Summary Layout, Totals & Sorting implementation"
---

# Tasks: Finance Summary Layout, Totals & Sorting

**Input**: Design documents from `/specs/011-finance-summary-enhancements/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-summary-ui.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Charts Above Fund-Type Progress & Period-Bounded Trend (Priority: P1) 🎯 MVP

**Goal**: Move `.charts-row` above **Fund-Type Progress** and bound Chart 2 (`Fund-Type Progress Over Time`) to end at `state.selectedMonth`

**Independent Test**: Opening `/finance-status` shows `.charts-row` above **Fund-Type Progress**; selecting an earlier Period ends Chart 2 at that month

- [X] T001 [US1] Move `.charts-row` immediately below `#summary-cards` and above **Fund-Type Progress** in `static/finance-status.html`
- [X] T002 [US1] Update `buildMonthAxis(rangeKey, items, endMonth)` and `renderTrendChart()` in `static/finance-status.js` to bound data and axis to `<= state.selectedMonth`

---

## Phase 2: User Story 2 - Total/Sum Row in Fund-Type Progress (Priority: P2)

**Goal**: Add a pinned `<tfoot>` **Total** row at the bottom of **Fund-Type Progress** summing `Current Status`, `Previous Month`, and `Monthly Progress (Δ)`

**Independent Test**: **Fund-Type Progress** displays a **Total** row at the bottom matching the sum of all rows (or `"N/A"` for Previous Month & Δ when no prior month exists)

- [X] T003 [US2] Add `<tfoot id="fund-summary-foot"></tfoot>` to the **Fund-Type Progress** table in `static/finance-status.html`
- [X] T004 [P] [US2] Add `tfoot tr` bold/top-border styling in `static/finance-status.css`
- [X] T005 [US2] Compute and render the **Total** row (`Current Status`, `Previous Month`, `Monthly Progress (Δ)`) into `#fund-summary-foot` in `static/finance-status.js`

---

## Phase 3: User Story 3 - Sortable Numeric Columns in Both Summary Tables (Priority: P3)

**Goal**: Support clicking `Current Status`, `Previous Month`, or `Monthly Progress (Δ)` headers in **Fund-Type Progress** and **Asset Class Breakdown** to sort descending/ascending while keeping **Total** pinned at the bottom

**Independent Test**: Clicking any of the three numeric headers toggles desc/asc order with a visual indicator; **Total** remains pinned in `<tfoot>`

- [X] T006 [US3] Add `sortable` class, `data-table="fund"|"asset"`, and `data-sort="current"|"previous"|"delta"` attributes to the three numeric `<th>` headers of both tables in `static/finance-status.html`
- [X] T007 [P] [US3] Add `.sortable` cursor/hover/sort-indicator styles in `static/finance-status.css`
- [X] T008 [US3] Implement `state.sort`, numeric row comparator (handling `null` safely), header click handlers, and header sort indicator updates in `static/finance-status.js`

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Update tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T009 [P] Extend `tests/test_finance_status_ui.py` to assert `fund-summary-foot`, `data-sort="current"`, and `.charts-row` appearing before `Fund-Type Progress`
- [X] T010 [P] Update `docs/features.md` to document the charts-first layout, **Total** row, period-bounded Chart 2, and sortable table columns
- [ ] T011 Run `python -m unittest discover -s tests` and validate against `specs/011-finance-summary-enhancements/quickstart.md`
