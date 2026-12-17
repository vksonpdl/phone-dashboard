---

description: "Task list for Asset Class Total Row & 40:60 Chart Ratio implementation"
---

# Tasks: Asset Class Total Row & 40:60 Chart Ratio

**Input**: Design documents from `/specs/012-finance-chart-ratio-totals/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-chart-ratio-totals.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Total/Sum Row in Asset Class Breakdown (Priority: P1) 🎯 MVP

**Goal**: Add a pinned `<tfoot>` **Total** row at the bottom of **Asset Class Breakdown** summing `Current Status`, `Previous Month`, and `Monthly Progress (Δ)`

**Independent Test**: **Asset Class Breakdown** displays a **Total** row at the bottom matching the sum of all line items (or `"N/A"` for Previous Month & Δ when no prior month exists) and stays pinned when sorted

- [X] T001 [US1] Add `<tfoot id="line-items-foot"></tfoot>` to the **Asset Class Breakdown** table in `static/finance-status.html`
- [X] T002 [US1] Compute and render the **Total** row (`Current Status`, `Previous Month`, `Monthly Progress (Δ)`) into `#line-items-foot` in `static/finance-status.js`

---

## Phase 2: User Story 2 - 40:60 Width Ratio for Side-by-Side Charts (Priority: P2)

**Goal**: Update `.charts-row` to a 40:60 (`2fr 3fr`) horizontal ratio on desktop/tablet viewports, stacking cleanly to 1 column on mobile (`<= 768px`)

**Independent Test**: On desktop/tablet viewports, Chart 1 occupies 40% and Chart 2 occupies 60% of `.charts-row` without horizontal overflow

- [X] T003 [P] [US2] Update `.charts-row` to `grid-template-columns: 2fr 3fr` with `@media (max-width: 768px)` single-column fallback in `static/finance-status.css`

---

## Phase 3: Polish & Documentation Synchronization

**Purpose**: Update tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T004 [P] Extend `tests/test_finance_status_ui.py` to assert `line-items-foot` is present in `GET /finance-status`
- [X] T005 [P] Update `docs/features.md` to document the **Asset Class Breakdown** **Total** row and 40:60 chart width ratio
- [ ] T006 Run `python -m unittest discover -s tests` and validate against `specs/012-finance-chart-ratio-totals/quickstart.md`
