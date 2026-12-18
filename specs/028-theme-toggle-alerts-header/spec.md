# Feature Specification: Theme Toggle Consistency & Alerts Header Rename

**Feature Branch**: `028-theme-toggle-alerts-header`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Dark/Light Mode Toggle Consistency: Update the Dark/Light mode toggle button in the Finance Status Tracker to match the design, placement, and behavior of the toggle button in the Patoli MotoHub-dashboard. Table Header Rename in Alerts Tab: In the Alerts tab of Patoli MotoHub-dashboard, rename the table column header from CREATED AT to GENERATED AT."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Consistent Dark/Light Mode Toggle in Finance Status Tracker (Priority: P1)

A user switching between **Patoli MotoHub-dashboard** and **Finance Status Tracker** wants the Dark/Light mode toggle button to look, sit in the header, and behave identically in both dashboards so theme switching feels unified and predictable.

**Why this priority**: Visual and behavioral consistency across both dashboards prevents confusion and delivers a cohesive experience.

**Independent Test**: Can be tested by opening both **Patoli MotoHub-dashboard** and **Finance Status Tracker**, comparing the toggle button placement in the header controls, label/icon format (`🌙 Dark` / `☀️ Light`), styling, and click behavior (toggling theme and persisting preference).

**Acceptance Scenarios**:

1. **Given** a user opens **Finance Status Tracker**, **When** they inspect the header controls, **Then** the Dark/Light mode toggle button matches the **Patoli MotoHub-dashboard** toggle button in design, header placement, and label/icon format (`🌙 Dark` / `☀️ Light`).
2. **Given** the user clicks the Dark/Light mode toggle button in **Finance Status Tracker**, **When** the theme switches between Dark and Light modes, **Then** all Finance Status Tracker surfaces, tables, modals, dropdowns, buttons, and charts update smoothly and the preference persists across reloads.

---

### User Story 2 - Rename Alerts Table Column Header to GENERATED AT (Priority: P2)

A user viewing the **Alerts** tab in **Patoli MotoHub-dashboard** wants the timestamp column header to read **GENERATED AT** instead of **CREATED AT** while retaining all existing sorting and indicator behavior.

**Why this priority**: Clarifies that the timestamp represents when each alert was generated without altering underlying sorting or data semantics.

**Independent Test**: Can be tested by opening the **Alerts** tab in **Patoli MotoHub-dashboard**, verifying the second column header reads **GENERATED AT**, and clicking it to verify ascending/descending sort toggling, sort indicator display, and page-1 reset.

**Acceptance Scenarios**:

1. **Given** a user opens the **Alerts** tab in **Patoli MotoHub-dashboard**, **When** the alerts table renders, **Then** the timestamp column header displays **GENERATED AT** (instead of **CREATED AT**).
2. **Given** the user clicks the **GENERATED AT** column header, **When** sorting triggers, **Then** alerts sort by generation timestamp (`created_at`), display the active sort indicator (`▲` / `▼`), and reset to page 1.

---

### Edge Cases

- **Theme Preference Synchronization**: When both dashboards run on the same origin, persisting and reading the theme preference consistently ensures seamless navigation between **Patoli MotoHub-dashboard** and **Finance Status Tracker**.
- **Existing Automated Tests**: Any existing UI tests referencing the old toggle or `"Created At"` header text are updated to match the new consistent toggle and **GENERATED AT** header.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Dark/Light mode toggle button in **Finance Status Tracker** MUST match the design, header placement, label/icon format (`🌙 Dark` / `☀️ Light`), and behavior of the toggle button in **Patoli MotoHub-dashboard**.
- **FR-002**: Clicking the Dark/Light mode toggle in **Finance Status Tracker** MUST toggle between Light and Dark themes across all Finance Status Tracker UI components and charts and persist the selected theme across page reloads.
- **FR-003**: In the **Alerts** tab of **Patoli MotoHub-dashboard**, the table column header previously labeled `Created At` / `CREATED AT` MUST be renamed to `Generated At` (rendered uppercase as `GENERATED AT` by table header styling).
- **FR-004**: Clicking the **GENERATED AT** column header MUST preserve interactive ascending/descending sorting on the alert timestamp, active sort indicator display, and page-1 reset behavior.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of **Finance Status Tracker** header and theme toggle checks verify matching design, placement, and Dark/Light switching behavior with **Patoli MotoHub-dashboard**.
- **SC-002**: 100% of **Alerts** tab renders display **GENERATED AT** as the timestamp column header and preserve interactive sorting without regressions.

## Assumptions

- Underlying backend API sorting parameter (`sort_by=created_at`) and PostgreSQL column name (`created_at`) remain unchanged; only the UI column header label changes to **GENERATED AT**.
- Existing documentation (`docs/features.md` if applicable) will be checked for accuracy.
