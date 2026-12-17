# Feature Specification: Finance Status Charts

**Feature Branch**: `009-finance-status-charts`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "enhance Finance Status Tracker dashboard and add two charts (in same row) after Fund-Type Progress in Index/Summary page. chart 1: chart (in round) to show the Fund-Type Progress allocation. chart 2: Fund-Type Progress by every month from beginning (only show current status of each Fund-Type in every month)"

## Clarifications

### Session 2026-12-17

- Q: Chart 2 time-range dropdown & interactive point inspection? → A: Chart 2 includes a time-range dropdown (`Last 1 Year` [default], `2 Years`, `3 Years`, `5 Years`, `10 Years`, `Complete`), and both Chart 1 and Chart 2 support hover/mouseover and click/select to inspect the exact value at that point in time.
- Q: In Chart 2's time-range window, how should missing months be shown on the chart? → A: Continuous monthly axis with gaps in the line and `"Missing"` shown on hover/select for unrecorded months.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Side-by-Side Charts Row After Fund-Type Progress (Priority: P1)

A user viewing the **Index / Summary** tab on `/finance-status` wants to see two visual charts placed side by side in the same row immediately below the **Fund-Type Progress** section (and above **Asset Class Breakdown**) so they can grasp allocation and historical trends at a glance.

**Why this priority**: Visual placement and responsive two-column layout establish the core dashboard enhancement without disrupting existing summary cards or breakdown tables.

**Independent Test**: Can be tested by opening `/finance-status` with recorded snapshots and verifying two charts appear in a single horizontal row directly after **Fund-Type Progress** on desktop/tablet viewports (and wrap cleanly on narrow mobile screens).

**Acceptance Scenarios**:

1. **Given** financial snapshots are loaded on the **Index / Summary** tab, **When** the page renders, **Then** a two-chart row appears immediately after **Fund-Type Progress** and before **Asset Class Breakdown**.
2. **Given** the user switches the selected `Year & Month` or adds new snapshots in **Add Finance Summary**, **When** the summary refreshes, **Then** the charts update automatically without a page reload.

---

### User Story 2 - Chart 1: Round Fund-Type Allocation Chart (Priority: P2)

A user wants a circular (round) chart showing how their current portfolio for the selected month is allocated across `Type of Fund` categories, with a clear legend showing each fund type's share and value.

**Why this priority**: Seeing percentage allocation across fund types makes it immediately obvious where funds are concentrated.

**Independent Test**: Can be tested by selecting a month with multiple positive fund-type balances and verifying the round chart displays proportional slices, distinct colors, and matching legend percentages summing to 100%.

**Acceptance Scenarios**:

1. **Given** the selected month has positive balances across multiple `Type of Fund` categories, **When** Chart 1 renders, **Then** it displays a round (donut/pie) chart with one slice per positive fund type and a legend showing each category's name, current status, and percentage share.
2. **Given** a `Type of Fund` has a zero or negative total (such as `Debt`), **When** Chart 1 calculates allocation slices, **Then** non-positive categories are excluded from the positive allocation slices (with a brief note if omitted) so slice percentages remain valid and sum to 100%.
3. **Given** a user hovers over or clicks/selects a slice in Chart 1, **When** the pointer or selection lands on that slice, **Then** the chart displays that fund type's exact `Current Status` value and percentage share.

---

### User Story 3 - Chart 2: Monthly Fund-Type Current Status Trend Chart with Time-Range Filter (Priority: P3)

A user wants a historical trend chart with a time-range dropdown (`Last 1 Year` [default], `2 Years`, `3 Years`, `5 Years`, `10 Years`, `Complete`) showing only the **Current Status** total of each `Type of Fund` per month across a continuous monthly axis, with missing months shown as gaps and interactive hover/select tooltips showing exact values.

**Why this priority**: Tracking each fund type's balance trajectory across selectable time windows reveals long-term growth, withdrawals, and debt paydown without cluttering the view.

**Independent Test**: Can be tested by loading snapshots across multiple months (including a skipped month), verifying the dropdown defaults to `Last 1 Year`, switching to `Complete` and other ranges, hovering/clicking points to see exact values, and verifying missing months appear as line gaps labeled `"Missing"`.

**Acceptance Scenarios**:

1. **Given** snapshots exist across multiple months, **When** Chart 2 renders initially, **Then** its time-range dropdown defaults to `Last 1 Year` and plots a continuous monthly axis for the last 12 months, showing one series per `Type of Fund` using only its `Current Status` total in each month.
2. **Given** the user selects `2 Years`, `3 Years`, `5 Years`, `10 Years`, or `Complete` in the dropdown, **When** the selection changes, **Then** Chart 2 updates immediately to plot that time window (with `Complete` spanning from the earliest recorded month to the latest).
3. **Given** one or more calendar months within the selected window have no recorded snapshots (or no data for a fund type), **When** Chart 2 renders, **Then** those months appear on the axis with a gap in the line (not plotted as `0`) and display `"Missing"` when hovered or selected.
4. **Given** a user hovers over or clicks/selects a month/point on Chart 2, **When** the interaction occurs, **Then** the chart displays the exact `Current Status` value (or `"Missing"`) for each `Type of Fund` at that month.

---

### Edge Cases

- What happens when no financial snapshots exist? Both chart containers must display a clear empty-state message rather than blank or broken graphics.
- What happens when only a single month of data exists? Chart 1 displays the allocation for that month, and Chart 2 displays the single-month data points cleanly.
- What happens when all fund types in the selected month are zero or negative? Chart 1 displays a clear message indicating no positive allocation to chart, while Chart 2 still plots the signed historical balances.
- What happens on narrow mobile screens? The two side-by-side charts stack vertically so neither chart is clipped or forces horizontal scrolling.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The **Index / Summary** tab MUST display a two-chart row immediately after the **Fund-Type Progress** section and before **Asset Class Breakdown**, placing Chart 1 and Chart 2 side by side on standard viewports and stacking cleanly on narrow mobile screens.
- **FR-002**: **Chart 1 (Fund-Type Allocation)** MUST render a round (donut/pie) chart representing the allocation of `Type of Fund` **Current Status** totals for the selected `Year & Month`, accompanied by a legend showing each fund type's name, value, and percentage share.
- **FR-003**: **Chart 1** MUST exclude zero and negative fund-type totals from positive allocation slices (displaying a clear note when any are omitted, or an empty-allocation message if none are positive).
- **FR-004**: **Chart 2 (Fund-Type Progress Over Time)** MUST provide a time-range dropdown with options `Last 1 Year` (default), `2 Years`, `3 Years`, `5 Years`, `10 Years`, and `Complete` (spanning from the earliest recorded month to the latest), and MUST plot a continuous chronological `YYYY-MM` monthly axis showing one series per `Type of Fund` using only that fund type's **Current Status** total in each month.
- **FR-005**: **Chart 2** MUST represent unrecorded/missing months within the selected time window as gaps in the series line (not plotted as `0`) and label them as `"Missing"` when inspected.
- **FR-006**: **Chart 2** MUST support signed values (including negative balances such as `Debt`) with a clear legend and readable axis labels.
- **FR-007**: Both **Chart 1** and **Chart 2** MUST support interactive hover (mouseover) and click/select inspection so the user can view the exact point-in-time value (including percentage share on Chart 1, and per-fund-type values or `"Missing"` on Chart 2).
- **FR-008**: Both charts MUST update automatically whenever the user changes the selected `Year & Month`, changes Chart 2's time-range dropdown, clicks Refresh, or adds new records via the **Add Finance Summary** tab.

### Key Entities

- **Allocation Slice**: Represents a positive `Type of Fund` total in the selected month (`label`, `value`, `percentage`, `color`).
- **Fund-Type Time Series**: Represents a `Type of Fund` across all chronological `Year & Month` periods (`label`, `color`, ordered list of `Current Status` values per month).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Both charts render side by side in the same row after **Fund-Type Progress** on desktop/tablet viewports with zero horizontal page overflow.
- **SC-002**: Chart 1 slice percentages sum to 100% (within rounding tolerance) and match the **Fund-Type Progress** `Current Status` values for the selected month.
- **SC-003**: Chart 2 displays 100% of recorded months from earliest to latest in chronological order, with each plotted value matching that `Type of Fund`'s `Current Status` total for that month.
- **SC-004**: Both charts render with zero external network/CDN dependencies and update immediately when data or the selected month changes.

## Assumptions

- Consistent with Project Constitution Principle II (Lightweight Vanilla Frontend) and Principle IV (Minimalist Dependency Policy), both charts will be rendered natively in the browser (without external charting libraries or CDN dependencies).
- Consistent with Project Constitution Principle VI (Documentation Synchronization), implementing these charts will include reviewing and updating `docs/features.md` (and `README.md` if needed).
