# Feature Specification: Asset Class Total Row & 40:60 Chart Ratio

**Feature Branch**: `012-finance-chart-ratio-totals`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "Required Enhancement to index/Summary of 'Finance Status Tracker': #1) add one total/sum row to 'Asset Class Breakdown' showing total Current Status, total Previous Month and total Monthly Progress; #2) Fund-Type Allocation and Fund-Type Progress Over Time charts within the row - make 40:60 ratio"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Total/Sum Row in Asset Class Breakdown (Priority: P1)

A user reviewing the **Asset Class Breakdown** table on the **Index / Summary** tab wants a **Total** summary row pinned at the bottom of the table showing total **Current Status**, total **Previous Month**, and total **Monthly Progress (Δ)** across all asset-class line items.

**Why this priority**: A table-level total row lets users verify that individual asset-class entries sum up to the portfolio totals without manual calculation.

**Independent Test**: Can be tested by viewing **Asset Class Breakdown** with recorded snapshots and verifying the bottom **Total** row equals the sum of all line items for Current Status, Previous Month, and Monthly Progress (Δ), remaining pinned at the bottom when columns are sorted.

**Acceptance Scenarios**:

1. **Given** the selected month has one or more asset-class entries, **When** **Asset Class Breakdown** renders, **Then** a **Total** row appears at the bottom showing summed `Current Status`, summed `Previous Month`, and summed `Monthly Progress (Δ)`.
2. **Given** no prior month exists for the selected period, **When** **Asset Class Breakdown** renders, **Then** the **Total** row shows `"N/A"` for `Previous Month` and `Monthly Progress (Δ)`.
3. **Given** the user sorts **Asset Class Breakdown** by any numeric column, **When** the rows reorder, **Then** the **Total** row remains pinned at the bottom of the table.

---

### User Story 2 - 40:60 Width Ratio for Side-by-Side Charts (Priority: P2)

A user viewing the two charts on **Index / Summary** wants **Fund-Type Allocation** to occupy 40% of the row width and **Fund-Type Progress Over Time** to occupy 60% of the row width on desktop/tablet screens so the multi-month trend chart has more horizontal breathing room.

**Why this priority**: The time-series trend chart displays many monthly points and benefits from a wider canvas than the compact round allocation chart.

**Independent Test**: Can be tested on a standard desktop/tablet viewport by inspecting the two-chart row and confirming **Fund-Type Allocation** takes 40% width and **Fund-Type Progress Over Time** takes 60% width, while stacking into a single column on narrow mobile screens.

**Acceptance Scenarios**:

1. **Given** the user views `/finance-status` on a desktop or tablet viewport, **When** the two-chart row renders, **Then** **Fund-Type Allocation** and **Fund-Type Progress Over Time** are laid out in a 40:60 horizontal width ratio.
2. **Given** the user views `/finance-status` on a narrow mobile screen, **When** the two-chart row renders, **Then** both charts stack vertically in a single column without horizontal overflow.

---

### Edge Cases

- What happens when `Asset Class Breakdown` has zero entries? The **Total** row should be empty/hidden or show `0` cleanly alongside the empty state.
- What happens on narrow mobile viewports (`<= 768px`)? The 40:60 split collapses cleanly into a single vertical column so neither chart is cramped.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The **Asset Class Breakdown** table MUST include a **Total** row pinned at the bottom displaying the sum of **Current Status**, sum of **Previous Month** (or `"N/A"` if no prior month exists), and sum of **Monthly Progress (Δ)** (or `"N/A"` if no prior month exists).
- **FR-002**: Sorting **Asset Class Breakdown** by any column MUST keep its **Total** row pinned at the bottom of the table.
- **FR-003**: The two-chart row on **Index / Summary** MUST allocate 40% width to **Fund-Type Allocation** and 60% width to **Fund-Type Progress Over Time** on standard desktop/tablet viewports, stacking cleanly to a single column on narrow mobile screens.

### Key Entities

- **Asset Class Totals**: `{ currentTotal, previousTotal, deltaTotal }` summed across all line items in the selected month.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The **Total** row in **Asset Class Breakdown** equals the exact arithmetic sum of all asset-class rows in 100% of views and stays pinned at the bottom when sorted.
- **SC-002**: On desktop/tablet viewports, **Fund-Type Allocation** and **Fund-Type Progress Over Time** render in a 40:60 width ratio with zero horizontal overflow.

## Assumptions

- Consistent with Project Constitution Principle VI (Documentation Synchronization), `docs/features.md` will be updated to note the **Asset Class Breakdown** Total row and 40:60 chart layout.
