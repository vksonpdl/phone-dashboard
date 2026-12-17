---

description: "Task list for Finance Status Charts implementation"
---

# Tasks: Finance Status Charts

**Input**: Design documents from `/specs/009-finance-status-charts/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-status-charts.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Layout (User Story 1 - Side-by-Side Charts Row) 🎯 MVP

**Goal**: Add the responsive two-column charts row immediately after **Fund-Type Progress** and before **Asset Class Breakdown** in `/finance-status`

**Independent Test**: Opening `/finance-status` displays both chart cards side by side after **Fund-Type Progress** on desktop/tablet and stacked on narrow mobile screens

- [X] T001 [US1] Add `.charts-row` container with Chart 1 (`Fund-Type Allocation`) and Chart 2 (`Fund-Type Progress Over Time` + `<select id="chart-range-select">` with `1y` [default], `2y`, `3y`, `5y`, `10y`, `all`) immediately after Fund-Type Progress in `static/finance-status.html`
- [X] T002 [P] [US1] Add responsive 2-column `.charts-row` grid, SVG chart container, legend, and interactive hover/select readout styles in `static/finance-status.css`
- [X] T003 [P] [US1] Extend `tests/test_finance_status_ui.py` to assert Chart 1, Chart 2, and `#chart-range-select` are present in `GET /finance-status`

---

## Phase 2: User Story 2 - Chart 1: Round Fund-Type Allocation Chart (Priority: P2)

**Goal**: Render the inline SVG donut chart for the selected month's positive `Type of Fund` totals with legend, non-positive omission note, and hover/click slice inspection

**Independent Test**: Selecting a month renders proportional SVG donut slices summing to 100%, omits non-positive categories with a note, and displays exact value + percentage on hover/click

- [X] T004 [US2] Implement deterministic fund-type color palette and inline SVG donut chart renderer (`renderAllocationChart`) excluding zero/negative fund types with omission note and legend in `static/finance-status.js`
- [X] T005 [US2] Add hover (`mouseenter`) and click/select handlers on Chart 1 slices and legend items to display exact `Current Status` and percentage share in the Chart 1 readout in `static/finance-status.js`

---

## Phase 3: User Story 3 - Chart 2: Monthly Fund-Type Current Status Trend Chart (Priority: P3)

**Goal**: Render the inline SVG multi-series trend chart with time-range dropdown (`Last 1 Year` default, `2 Years`, `3 Years`, `5 Years`, `10 Years`, `Complete`), continuous monthly axis with gaps for missing months, signed zero baseline, and hover/click month inspection

**Independent Test**: Changing `#chart-range-select` updates the continuous monthly axis; missing months break the line into gaps and show `"Missing"` on hover/click; negative values plot below zero

- [X] T006 [US3] Implement continuous `YYYY-MM` timeline builder (`buildMonthAxis(rangeKey, items)`) supporting `1y` (default), `2y`, `3y`, `5y`, `10y`, and `all` (`Complete`), mapping unrecorded months to `null` in `static/finance-status.js`
- [X] T007 [US3] Implement inline SVG multi-series trend chart (`renderTrendChart`) plotting only `Current Status` per `Type of Fund` with line gaps for `null`/missing months, zero baseline for negative values, legend, and `#chart-range-select` change listener in `static/finance-status.js`
- [X] T008 [US3] Add interactive hover (`mouseenter`) and click/select month columns/points on Chart 2 to display each `Type of Fund`'s `Current Status` or `"Missing"` for that month in `static/finance-status.js`

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Synchronize project documentation per Constitution Principle VI and validate

- [X] T009 [P] Update `docs/features.md` to document Chart 1 (round allocation), Chart 2 (time-range selector, continuous monthly `Current Status` trend with missing-month gaps), and hover/select inspection
- [ ] T010 Run `python -m unittest discover -s tests` and validate against `specs/009-finance-status-charts/quickstart.md`
