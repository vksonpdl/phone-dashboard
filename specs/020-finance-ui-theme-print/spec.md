# Feature Specification: Finance UI Table, Theme Toggle & Print

**Feature Branch**: `020-finance-ui-theme-print`

**Created**: 2026-12-18

**Status**: Draft

## Clarifications

### Session 2026-12-18

- Q: Should the Print button be available only on Summary or on all tabs? → A: Make the **Print** button available on all tabs in Finance Status Tracker (`Summary`, `Finance Summary Updater`, and `Config Mapping`), positioned immediately to the left of each tab's **Refresh** button.

**Input**: User description: "Update the Finance Status Tracker UI with the following three enhancements: Refactor 'Allowed Type of Fund - Asset Class / Type mapping' Display: Update the 'Allowed Type of Fund - Asset Class / Type mapping' section in the Finance Summary Updater tab to display the mappings in a simple, clean tabular format (look-and-feel update only—do not change data fetching or mapping logic). Add Dark Mode / Light Mode Toggle: Introduce a Dark Mode / Light Mode toggle option that applies across the entire Finance Status Tracker interface, smoothly switching colors for backgrounds, text, tables, modals, dropdowns, buttons, and charts between light and dark themes. Add Print-to-PDF Button on the 'Summary' Tab: Add a 'Print' button on the Summary tab of the Finance Status Tracker, positioned immediately to the left of the existing 'Refresh' button. Clicking this button should trigger printing/exporting the Summary tab view as a PDF (formatted cleanly for print without cluttering UI controls like the toggle or action buttons)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Tabular Allowed Mappings Display in Finance Summary Updater (Priority: P1)

A user viewing **Finance Summary Updater** wants the **"Allowed Type of Fund - Asset Class / Type mapping"** section displayed as a simple, clean table (`Type of Fund`, `Allowed Asset Class / Type(s)`) instead of grouped cards so permitted combinations are quick to scan without altering any underlying data fetching or mapping behavior.

**Why this priority**: A clean tabular layout improves readability immediately with zero backend or logic risk.

**Independent Test**: Can be tested by opening **Finance Summary Updater** and verifying **"Allowed Type of Fund - Asset Class / Type mapping"** renders in a clean table above **Add New Record** with all active mappings from the API.

**Acceptance Scenarios**:

1. **Given** active mappings are loaded in **Finance Summary Updater**, **When** **"Allowed Type of Fund - Asset Class / Type mapping"** renders, **Then** it displays the mappings in a clean tabular format above **Add New Record** using the existing fetched mapping data.

---

### User Story 2 - Dark Mode / Light Mode Theme Toggle (Priority: P2)

A user using the Finance Status Tracker wants a Dark Mode / Light Mode toggle in the interface so they can switch between dark and light themes across all tabs, cards, tables, modals, dropdowns, buttons, and charts with smooth transitions and preserved preference.

**Why this priority**: Supporting both light and dark viewing environments makes the dashboard comfortable in bright daylight and low-light use.

**Independent Test**: Can be tested by clicking the theme toggle and verifying backgrounds, text, tables, modals, dropdowns, buttons, and chart labels/axes update across **Summary**, **Finance Summary Updater**, and **Config Mapping**, and persist across page reloads.

**Acceptance Scenarios**:

1. **Given** the user clicks the **Dark / Light Mode** toggle, **When** the theme switches, **Then** all UI surfaces (backgrounds, text, cards, tables, modals, dropdowns, buttons, and SVG chart axes/labels/gridlines) transition smoothly to the selected theme.
2. **Given** the user selects Light Mode (or Dark Mode), **When** the page is reloaded, **Then** the chosen theme preference is remembered and applied automatically.

---

### User Story 3 - Clean Print-to-PDF Button Across All Tabs (Priority: P3)

A user viewing any tab in the Finance Status Tracker (**Summary**, **Finance Summary Updater**, or **Config Mapping**) wants a **Print** button immediately to the left of **Refresh** so they can print or export the active tab's view cleanly to PDF without cluttering UI controls such as navigation tabs, the theme toggle, or toolbar action buttons.

**Why this priority**: Exporting clean monthly summaries, period records/mappings, or configuration tables as PDFs enables easy archiving and sharing across all views.

**Independent Test**: Can be tested on **Summary**, **Finance Summary Updater**, and **Config Mapping** by verifying a **Print** button appears immediately to the left of each tab's **Refresh** button, clicking it invokes the browser print/PDF dialog, and print styling hides non-report controls while rendering the active tab's tables/charts cleanly on light paper.

**Acceptance Scenarios**:

1. **Given** the user opens any tab (**Summary**, **Finance Summary Updater**, or **Config Mapping**), **When** viewing that tab's toolbar, **Then** a **Print** button is positioned immediately to the left of the **Refresh** button.
2. **Given** the user clicks **Print** on the active tab, **When** print layout is applied, **Then** navigation tabs, the theme toggle, toolbar action buttons, and interactive hover/action clutter are hidden, and the active tab's report content (cards, charts, and tables) renders cleanly with high-contrast print colors.

---

### Edge Cases

- **Empty Allowed Mappings**: If zero active mappings exist, the tabular **"Allowed Type of Fund - Asset Class / Type mapping"** section displays a clean empty-state row.
- **Printing While in Dark Mode**: Printing **Summary** while Dark Mode is active must still format text, cards, tables, and chart labels cleanly on a white/light print background so PDF exports remain legible.
- **Printing Without Storage Access**: If browser local storage is restricted, the theme toggle still switches themes in-memory for the current session without errors.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: **Finance Summary Updater** MUST render **"Allowed Type of Fund - Asset Class / Type mapping"** in a simple, clean tabular format without changing data fetching or mapping logic.
- **FR-002**: Finance Status Tracker MUST provide a **Dark Mode / Light Mode** toggle control in the header that switches colors across the entire interface (backgrounds, text, cards, tables, modals, dropdowns, buttons, and charts) with smooth transitions.
- **FR-003**: Theme selection MUST persist across reloads using browser local storage, defaulting to Dark Mode when no preference is stored.
- **FR-004**: Each tab (**Summary**, **Finance Summary Updater**, and **Config Mapping**) MUST include a **Print** button positioned immediately to the left of its **Refresh** button that triggers browser print/PDF export.
- **FR-005**: Print styles MUST hide cluttering UI controls (navigation tabs, theme toggle, **Print**/**Refresh** buttons, interactive hover/click readouts, and row/form action controls) and format the active tab's cards, charts, and tables cleanly for PDF/paper output regardless of active screen theme.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: **"Allowed Type of Fund - Asset Class / Type mapping"** renders 100% of active mappings in a table without altering API calls or filtering behavior.
- **SC-002**: Toggling between Dark Mode and Light Mode updates 100% of interface surfaces and chart text/grid colors cleanly and persists across reloads.
- **SC-003**: **Print** appears immediately to the left of **Refresh** on all 3 tabs (**Summary**, **Finance Summary Updater**, and **Config Mapping**), triggers print/PDF export, and produces a clean print layout free of navigation/action buttons.
- **SC-004**: All automated UI and backend tests pass after implementation.

## Assumptions

- Browser `window.print()` with dedicated `@media print` CSS rules provides standard cross-platform Print-to-PDF export without external libraries (Constitution Principle II).
- Default theme remains Dark Mode to preserve existing visual continuity when no user preference is saved.
- Documentation (`docs/features.md`) will be updated alongside implementation per project governance.
