# Feature Specification: Gold Purchase Dual-Axis Chart

**Feature Branch**: `047-gold-purchase-chart`

**Created**: 2026-12-20

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker UI and `/api/v1/finance/*` endpoints; reuses existing Gold Purchase data already fetched under session/CSRF protection)

**Input**: User description: "Add an interactive data visualization chart to the Gold Purchase tab of the Finance Status Tracker in the Patoli MotoHub Flask application—placed directly above the Gold Purchase Details section—to showcase both Purchase Amount and Weight Purchased (g) across every purchase date."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Dual-Metric Chronological Gold Purchase Chart (Priority: P1)

As a Finance Status Tracker user viewing the Gold Purchase tab, I want an interactive dual-axis chart placed directly above the Gold Purchase Details section showing Purchase Amount (₹) as vertical bars and Weight Purchased (g) as a plotted line with markers chronologically by purchase date, with hover/tap tooltips showing Date, Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g), so I can visualize spending and accumulated gold weight trends at a glance.

**Why this priority**: Visualizing both monetary spend and gram weight side-by-side in chronological order is the core value of this feature.

**Independent Test**: Open the Gold Purchase tab while logged in with multiple gold purchase entries, verify the chart card renders directly above the Gold Purchase Details section, confirm dates are ordered chronologically (aggregating same-date entries), verify bars (left Y-axis, ₹) and line+markers (right Y-axis, g) render cleanly in Light/Dark theme, and hover/tap a point to confirm the tooltip shows Date, Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g).

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the Gold Purchase tab with one or more purchase entries, **When** the tab renders, **Then** a chart card is displayed directly above the Gold Purchase Details section (below Scheme Summary) on both desktop and mobile viewports.
2. **Given** gold purchase entries exist (including multiple entries on the same date), **When** the chart renders, **Then** entries are sorted chronologically by Purchase Date, same-date entries are aggregated (`sum(purchaseAmount)`, `sum(weightGrams)`, weighted average `amount / weight`), vertical bars represent Purchase Amount (₹) on the left Y-axis, and a line with markers represents Weight Purchased (g) on the right Y-axis.
3. **Given** the user hovers or taps on a date's bar/marker, **When** the tooltip displays, **Then** it shows the exact Date, Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g).

---

### User Story 2 - Live Synchronization & Empty-State Handling (Priority: P1)

As a Finance Status Tracker user, I want the chart to populate from the existing Gold Purchase API payload, refresh automatically whenever I add, edit, or delete a gold purchase, and show a clean empty-state placeholder when zero purchases exist, so the visualization is always in sync and never throws errors.

**Why this priority**: Keeps the chart synchronized with modal additions and inline edits without page reloads or broken canvases.

**Independent Test**: Start with zero gold purchases to verify the clean empty-state message renders without console errors; add a purchase via the Add Gold Purchase modal and verify the chart updates immediately; edit or delete a row and verify the chart updates immediately.

**Acceptance Scenarios**:

1. **Given** zero gold purchases exist, **When** the Gold Purchase tab loads, **Then** the chart card displays a clean empty-state placeholder message without rendering a broken chart or throwing console errors.
2. **Given** the user adds a new gold purchase via the Add Gold Purchase modal (or edits/deletes a row), **When** the save/delete completes, **Then** the chart re-renders immediately alongside the Gold Purchase Details table and totals without a full page reload.

### Edge Cases

- What happens when only a single purchase date exists? Both axes render cleanly with a centered single bar + marker and working hover/tap tooltip.
- What happens when multiple purchases occur on the same date? They are aggregated into one chronological date bucket (`totalAmount`, `totalWeight`, implied `goldRate = totalAmount / totalWeight`).
- What happens when the user toggles Light/Dark mode? Chart text, gridlines, and tooltip match the active theme cleanly.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Gold Purchase tab MUST render a chart section directly above the **Gold Purchase Details** section (and below **Scheme Summary**).
- **FR-002**: The chart MUST plot Purchase Date chronologically along the X-axis, aggregating multiple purchases on the same date.
- **FR-003**: The chart MUST render a dual-axis combo visualization with Purchase Amount (₹) on the left Y-axis (bars) and Weight Purchased (g) on the right Y-axis (line with data markers), including a clear legend and readable axis labels/gridlines matching Light/Dark themes.
- **FR-004**: Hovering or tapping a data point MUST display an interactive tooltip with exact Date, Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g).
- **FR-005**: The chart MUST consume `state.gold.entries` already fetched from `/api/v1/gold-purchase/entries` (no new/unversioned API endpoints) and MUST re-render automatically after add, edit, delete, or refresh actions.
- **FR-006**: When zero entries exist, the chart card MUST display a clean empty-state placeholder message without errors.

### Key Entities *(include if feature involves data)*

- **Gold Purchase Chart Series**: Chronologically ordered date buckets derived from `state.gold.entries` containing `date`, `purchaseAmount`, `weightGrams`, and `goldRate`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The Gold Purchase chart renders directly above Gold Purchase Details on both desktop and mobile viewports.
- **SC-002**: 100% of purchase dates appear in chronological order with matching Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g) tooltip details.
- **SC-003**: Adding, editing, or deleting a gold purchase updates the chart immediately without a page reload.
- **SC-004**: Empty and single-point datasets render cleanly with zero JavaScript errors.

## Assumptions

- Using a lightweight vanilla SVG dual-axis combo chart (consistent with existing Finance Status Tracker charts and Constitution Principle II: Lightweight Vanilla Frontend, zero external chart library dependencies) works offline and across both Light and Dark themes.
