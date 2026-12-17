# Feature Specification: Finance Summary Layout, Totals & Sorting

**Feature Branch**: `011-finance-summary-enhancements`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "Required Enhancement to Index/Summary of Finance Status Tracker: #1) add one total/sum row to 'Fund-Type Progress' showing total Current Status, total Previous Month, and total Monthly Progress; #2) Fund-Type Progress Over Time to respect the Period dropdown (show data till the value selected in the Period dropdown); #3) move the 2 diagrams/charts (Fund-Type Allocation and Fund-Type Progress Over Time) above Fund-Type Progress; #4) add sorting to 'Fund-Type Progress' and 'Asset Class Breakdown' tables when clicking the header of Current Status, Previous Month, or Monthly Progress (Δ), supporting both descending and ascending."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Charts Above Fund-Type Progress & Period-Bounded Trend (Priority: P1)

A user viewing the **Index / Summary** tab wants the two visual charts (**Fund-Type Allocation** and **Fund-Type Progress Over Time**) positioned immediately above **Fund-Type Progress** (right below the summary cards), and wants **Fund-Type Progress Over Time** to end at the month currently selected in the **Period** dropdown so historical snapshots can be explored as of any past month.

**Why this priority**: Placing charts near the top improves visual hierarchy, and syncing Chart 2 with the selected Period makes the entire summary view consistent for any chosen reporting month.

**Independent Test**: Can be tested by opening `/finance-status` with multi-month data, verifying the two-chart row appears above **Fund-Type Progress**, and changing the **Period** dropdown to an earlier month (e.g., `2025-06`) to confirm Chart 2 ends at `2025-06` and excludes later months.

**Acceptance Scenarios**:

1. **Given** snapshots are loaded on **Index / Summary**, **When** the page renders, **Then** the two-chart row appears above **Fund-Type Progress** and below the top summary cards.
2. **Given** the user selects an earlier `Year & Month` in the **Period** dropdown, **When** Chart 2 renders, **Then** its timeline ends at that selected month (showing data up to and including the selected period, bounded by the chart's time-range dropdown).

---

### User Story 2 - Total/Sum Row in Fund-Type Progress (Priority: P2)

A user reviewing the **Fund-Type Progress** table wants a **Total** summary row at the bottom of the table displaying the sum of **Current Status**, sum of **Previous Month**, and sum of **Monthly Progress (Δ)** across all fund types.

**Why this priority**: A table-level total row lets users verify the grand totals directly in the table without scanning back up to the summary cards.

**Independent Test**: Can be tested by viewing **Fund-Type Progress** for a month with multiple fund types and verifying the bottom **Total** row equals the sum of all fund-type rows for Current Status, Previous Month, and Monthly Progress (Δ) (with `"N/A"` for Previous Month and Δ when no prior month exists).

**Acceptance Scenarios**:

1. **Given** the selected month has one or more fund types, **When** **Fund-Type Progress** renders, **Then** a **Total** row appears at the bottom showing the summed `Current Status`, summed `Previous Month`, and summed `Monthly Progress (Δ)`.
2. **Given** no prior month exists for the selected period, **When** **Fund-Type Progress** renders, **Then** the **Total** row shows `"N/A"` for `Previous Month` and `Monthly Progress (Δ)`.

---

### User Story 3 - Sortable Numeric Columns in Both Summary Tables (Priority: P3)

A user wants to click the column headers for **Current Status**, **Previous Month**, or **Monthly Progress (Δ)** in either **Fund-Type Progress** or **Asset Class Breakdown** to sort rows in descending or ascending order, with the **Total** row in **Fund-Type Progress** always remaining pinned at the bottom.

**Why this priority**: Sorting lets users quickly surface their largest assets, biggest liabilities, or highest/lowest monthly movers.

**Independent Test**: Can be tested by clicking **Current Status**, **Previous Month**, and **Monthly Progress (Δ)** headers in both tables, verifying rows toggle between descending and ascending numeric order with a visible sort indicator, while the **Total** row stays fixed at the bottom.

**Acceptance Scenarios**:

1. **Given** a user clicks **Current Status**, **Previous Month**, or **Monthly Progress (Δ)** in **Fund-Type Progress** or **Asset Class Breakdown**, **When** the column was not previously sorted, **Then** the table rows sort in descending numeric order and display a sort direction indicator.
2. **Given** a user clicks the same sortable column header a second time, **When** it is already sorted descending, **Then** the table toggles to ascending numeric order (and toggles back to descending on subsequent clicks).
3. **Given** **Fund-Type Progress** is sorted by any column, **When** the rows reorder, **Then** the **Total** row remains pinned at the bottom of the table.

---

### Edge Cases

- What happens when sorting **Previous Month** or **Monthly Progress (Δ)** while no prior month exists (`null` / `"N/A"`)? Null/N/A values should remain in a predictable order without throwing errors.
- What happens when the user switches the **Period** dropdown after sorting a table? The active sort order should be preserved and applied to the newly selected month's rows.
- What happens when the **Period** is set to the earliest recorded month and Chart 2's range is `Last 1 Year`? Chart 2's continuous axis ends at that selected month, showing gaps/`"Missing"` for earlier unrecorded months.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The **Index / Summary** tab MUST place the two-chart row (**Fund-Type Allocation** and **Fund-Type Progress Over Time**) above the **Fund-Type Progress** section (immediately below the summary cards).
- **FR-002**: **Fund-Type Progress Over Time** (Chart 2) MUST respect the selected **Period** dropdown value by ending its monthly timeline at the selected `Year & Month` and excluding months after the selected period.
- **FR-003**: The **Fund-Type Progress** table MUST include a **Total** row at the bottom displaying the sum of **Current Status**, sum of **Previous Month** (or `"N/A"` if no prior month exists), and sum of **Monthly Progress (Δ)** (or `"N/A"` if no prior month exists).
- **FR-004**: Both **Fund-Type Progress** and **Asset Class Breakdown** tables MUST support sorting by clicking the **Current Status**, **Previous Month**, or **Monthly Progress (Δ)** column headers, toggling between descending and ascending numeric order with a clear visual sort indicator.
- **FR-005**: Sorting **Fund-Type Progress** MUST keep the **Total** row pinned at the bottom of the table regardless of sort column or direction.

### Key Entities

- **Table Sort State**: Per-table sorting configuration (`column`: `current` | `previous` | `delta` | `null`, `direction`: `desc` | `asc`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Changing the **Period** dropdown updates Chart 2 within 100ms so zero months after the selected period appear on the chart.
- **SC-002**: The **Total** row in **Fund-Type Progress** matches the exact arithmetic sum of all fund-type rows in 100% of views.
- **SC-003**: Clicking any of the three numeric headers in either table reorders rows accurately in descending/ascending order in 100% of clicks while keeping **Total** pinned at the bottom.

## Assumptions

- First click on an unsorted numeric column sorts **descending** (largest value first), and subsequent clicks toggle **ascending** / **descending**.
- Consistent with Project Constitution Principle VI (Documentation Synchronization), `docs/features.md` will be updated to reflect the new layout, Total row, period-bounded trend chart, and table sorting.
