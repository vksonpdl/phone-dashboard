# Feature Specification: Finance Dashboard Charts Layout

**Feature Branch**: `017-finance-charts-layout`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "Update the dashboard charts layout in the Finance Status Tracker with the following changes: Rename Chart: Rename the existing 'Fund-Type Allocation' diagram to 'Fund Type Allocation'. Add New Chart: Add a new diagram called 'Asset Class Type Allocation' (using the same style and behavior as 'Fund Type Allocation') displaying the allocation breakdown by asset_class_type. Layout and Alignment: Place 'Fund Type Allocation' on the left and 'Asset Class Type Allocation' on the right in the same row, split evenly at 50:50 width. Move the 'Fund-Type Progress Over Time' chart directly below both allocation diagrams, spanning the row beneath them."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Side-by-Side Fund Type & Asset Class Type Allocation Charts (Priority: P1)

A user viewing **Index / Summary** on the Finance Status Tracker wants to see both **Fund Type Allocation** (renamed from **Fund-Type Allocation**) and a new **Asset Class Type Allocation** chart side by side in a 50:50 row so they can compare portfolio distribution by fund category and by asset class at a glance for the selected period.

**Why this priority**: Pairing both allocation breakdowns side by side delivers immediate visual insight into both dimensions of the portfolio without scrolling.

**Independent Test**: Can be tested by opening **Index / Summary**, verifying the left allocation card is titled **Fund Type Allocation** and the right allocation card is titled **Asset Class Type Allocation** in an even 50:50 row, and hovering/clicking slices on both charts to inspect values and percentages.

**Acceptance Scenarios**:

1. **Given** financial status records exist for the selected period, **When** the user views **Index / Summary**, **Then** **Fund Type Allocation** appears on the left and **Asset Class Type Allocation** appears on the right in the same row at an even 50:50 width split.
2. **Given** the **Asset Class Type Allocation** chart is rendered, **When** the user hovers over or clicks any slice or legend item, **Then** it displays the asset class name, formatted amount, and percentage share using the same visual style and interaction behavior as **Fund Type Allocation**.

---

### User Story 2 - Full-Width Fund-Type Progress Over Time Below Allocation Row (Priority: P2)

A user viewing **Index / Summary** wants **Fund-Type Progress Over Time** positioned directly below the two allocation charts and spanning the full row width so the multi-month trend lines have ample horizontal space to read clearly.

**Why this priority**: Moving the time-series chart to its own full-width row below the 50:50 allocation pair prevents horizontal crowding and improves readability across multi-year ranges.

**Independent Test**: Can be tested by inspecting **Index / Summary** and verifying **Fund-Type Progress Over Time** appears below the **Fund Type Allocation** / **Asset Class Type Allocation** row, spans the full row width, and remains above **Fund-Type Progress**.

**Acceptance Scenarios**:

1. **Given** the user opens **Index / Summary**, **When** the charts render, **Then** **Fund-Type Progress Over Time** is placed directly beneath the 50:50 allocation row, spans the full container width, and remains above the **Fund-Type Progress** table.
2. **Given** the user changes the Period or Time Range dropdown, **When** the dashboard updates, **Then** both allocation charts and the full-width **Fund-Type Progress Over Time** chart refresh consistently.

---

### Edge Cases

- **No Positive Asset Class Balances**: If all asset classes in the selected period have zero or negative totals, **Asset Class Type Allocation** displays a clear empty-state message matching **Fund Type Allocation**.
- **Mixed Positive & Non-Positive Asset Classes**: Non-positive asset classes (e.g., negative Credit Card debt or zero balances) are excluded from **Asset Class Type Allocation** slices with a note explaining the exclusion, matching **Fund Type Allocation**.
- **Narrow Mobile Viewports**: On narrow screens where two side-by-side charts would become illegible, the 50:50 allocation row stacks vertically cleanly while preserving order (**Fund Type Allocation** first, **Asset Class Type Allocation** second, **Fund-Type Progress Over Time** third).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST rename the existing **Fund-Type Allocation** chart title to **Fund Type Allocation**.
- **FR-002**: System MUST add a new **Asset Class Type Allocation** donut/round chart displaying the positive allocation breakdown grouped by `Asset Class / Type` for the selected period.
- **FR-003**: **Asset Class Type Allocation** MUST match the visual style, legend, non-positive exclusion note, and hover/click slice readout behavior of **Fund Type Allocation**.
- **FR-004**: System MUST place **Fund Type Allocation** (left) and **Asset Class Type Allocation** (right) in the same row with an even 50:50 width split on desktop/tablet viewports.
- **FR-005**: System MUST move **Fund-Type Progress Over Time** directly below the allocation row, spanning the full row width beneath both allocation charts and remaining above the **Fund-Type Progress** table.

### Key Entities *(include if feature involves data)*

- **Asset Class Allocation Slice**: Aggregated positive `Current Status` total and percentage share for each `Asset Class / Type` within the selected period.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: **Index / Summary** displays **Fund Type Allocation** and **Asset Class Type Allocation** side by side at 50:50 width with **Fund-Type Progress Over Time** spanning 100% width directly below them.
- **SC-002**: 100% of positive `Asset Class / Type` categories for the selected period appear in **Asset Class Type Allocation** with interactive hover/click readouts matching **Fund Type Allocation**.
- **SC-003**: All existing and new automated UI tests pass after the layout and chart updates.

## Assumptions

- Grouping for **Asset Class Type Allocation** sums `Current Status` across all fund types per `Asset Class / Type` for the selected period (e.g., `HDFC` from `Savings` + `Emergency Fund`), then plots positive totals.
- On narrow mobile viewports (<= 820px), the two-column 50:50 row stacks into a single column to maintain chart legibility, consistent with existing responsive layout behavior.
- Documentation (`docs/features.md`) will be updated alongside implementation per project governance.
