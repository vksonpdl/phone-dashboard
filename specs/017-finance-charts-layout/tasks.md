---

description: "Task list for Finance Dashboard Charts Layout implementation"
---

# Tasks: Finance Dashboard Charts Layout

**Input**: Design documents from `/specs/017-finance-charts-layout/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-charts-layout.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Side-by-Side Fund Type & Asset Class Type Allocation Charts (Priority: P1) 🎯 MVP

**Goal**: Rename **Fund-Type Allocation** to **Fund Type Allocation**, add **Asset Class Type Allocation** with matching donut style and interaction, and lay both out side by side in a 50:50 row

**Independent Test**: Opening **Index / Summary** shows **Fund Type Allocation** (left) and **Asset Class Type Allocation** (right) in a 50:50 row with interactive hover/click slice readouts and non-positive exclusion notes

- [X] T001 [US1] Rename `"Fund-Type Allocation"` to `"Fund Type Allocation"` and add the `"Asset Class Type Allocation"` card (`#chart-asset-allocation-readout`, `#chart-asset-allocation`, `#chart-asset-allocation-note`) inside `.charts-row` in `static/finance-status.html`
- [X] T002 [P] [US1] Update `.charts-row` `grid-template-columns` to `1fr 1fr` (50:50 width split, collapsing to `1fr` at `max-width: 768px`) in `static/finance-status.css`
- [X] T003 [P] [US1] Extract shared `renderDonutChart()` helper and implement `renderAssetAllocationChart()` grouped by `assetClassType` (positive slices, non-positive exclusion note, legend, and hover/click readouts) in `static/finance-status.js`

---

## Phase 2: User Story 2 - Full-Width Fund-Type Progress Over Time Below Allocation Row (Priority: P2)

**Goal**: Place **Fund-Type Progress Over Time** directly below the 50:50 allocation row, spanning the full width beneath both charts and remaining above **Fund-Type Progress**

**Independent Test**: **Fund-Type Progress Over Time** renders below `.charts-row`, spans 100% container width, and precedes **Fund-Type Progress**

- [X] T004 [US2] Move the **Fund-Type Progress Over Time** card out of `.charts-row` into a full-width `.chart-full-row` container directly below `.charts-row` and above **Fund-Type Progress** in `static/finance-status.html`
- [X] T005 [P] [US2] Add `.chart-full-row` spacing (`margin-bottom: 20px`) in `static/finance-status.css`

---

## Phase 3: Polish & Documentation Synchronization

**Purpose**: Update UI tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T006 [P] Update `tests/test_finance_status_ui.py` to assert `"Fund Type Allocation"`, `"Asset Class Type Allocation"`, `"chart-asset-allocation"`, and DOM ordering (`charts-row` → `chart-trend` → `Fund-Type Progress`)
- [X] T007 [P] Update `docs/features.md` to document the 50:50 **Fund Type Allocation** & **Asset Class Type Allocation** row and the full-width **Fund-Type Progress Over Time** chart below them
- [ ] T008 Run `python -m unittest discover -s tests` and validate against `specs/017-finance-charts-layout/quickstart.md`

---

## Dependencies & Execution Order

- **Phase 1 (US1)**: `T001`, `T002`, `T003` touch separate files and can run in parallel.
- **Phase 2 (US2)**: `T004` edits `static/finance-status.html` (after `T001`); `T005` edits `static/finance-status.css` (after `T002`).
- **Phase 3 (Polish)**: `T006` and `T007` can run in parallel; `T008` runs after `T001`–`T007`.

## Parallel Example

```text
T001 (static/finance-status.html) | T002 (static/finance-status.css) | T003 (static/finance-status.js)
```

## Implementation Strategy

- **MVP First**: Complete `T001`–`T003` to deliver both 50:50 allocation donut charts.
- **Incremental Delivery**: Complete `T004`–`T005` to move the trend chart full-width below them, then `T006`–`T008` for tests and documentation.
