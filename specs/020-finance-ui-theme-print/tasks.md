---

description: "Task list for Finance UI Table, Theme Toggle & Print implementation"
---

# Tasks: Finance UI Table, Theme Toggle & Print

**Input**: Design documents from `/specs/020-finance-ui-theme-print/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/finance-ui-theme-print.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Tabular Allowed Mappings Display in Finance Summary Updater (Priority: P1) 🎯 MVP

**Goal**: Display **"Allowed Type of Fund - Asset Class / Type mapping"** in a simple, clean table without altering data fetching or mapping logic

**Independent Test**: **Finance Summary Updater** renders **"Allowed Type of Fund - Asset Class / Type mapping"** as a table (`Type of Fund`, `Allowed Asset Class / Type(s)`) above **Add New Record**

- [X] T001 [US1] Replace `#updater-allowed-mappings` card container with a `.table-wrap` table (`Type of Fund`, `Allowed Asset Class / Type(s)`, `<tbody id="updater-allowed-mappings">`) in `static/finance-status.html`
- [X] T002 [P] [US1] Update `renderAllowedMappingsSection()` in `static/finance-status.js` to render `<tr>` rows inside `#updater-allowed-mappings` without altering `loadMappings()` or `syncUpdaterAddDropdowns()`

---

## Phase 2: User Story 2 - Dark Mode / Light Mode Theme Toggle (Priority: P2)

**Goal**: Provide a Dark Mode / Light Mode toggle in the header that switches all UI surfaces and SVG charts smoothly and persists preference

**Independent Test**: Clicking `#theme-toggle-btn` switches backgrounds, text, tables, modals, dropdowns, buttons, and SVG charts between dark and light themes and persists across reloads

- [X] T003 [US2] Add `#theme-toggle-btn` to `<header>` in `static/finance-status.html`
- [X] T004 [P] [US2] Add `--chart-grid`, `--chart-axis`, `--chart-label` variables, `html[data-theme="light"]` overrides, and smooth color transitions in `static/finance-status.css`
- [X] T005 [P] [US2] Implement theme initialization & toggle handler (`localStorage["financeStatusTheme"]` with safe fallback) and use theme CSS variables in SVG chart rendering in `static/finance-status.js`

---

## Phase 3: User Story 3 - Clean Print-to-PDF Button Across All Tabs (Priority: P3)

**Goal**: Add a **Print** button immediately to the left of **Refresh** on all three tabs (**Summary**, **Finance Summary Updater**, **Config Mapping**) with clean `@media print` styling

**Independent Test**: Each tab shows **Print** immediately left of **Refresh**; clicking it opens `window.print()` with navigation tabs, theme toggle, action buttons, and hover prompts hidden

- [X] T006 [US3] Add `#print-summary-btn`, `#print-updater-btn`, and `#print-config-btn` (`.btn-print`) immediately to the left of each tab's Refresh button in `static/finance-status.html`
- [X] T007 [P] [US3] Add `.toolbar-actions` styling and `@media print` rules (forcing high-contrast light print colors and hiding non-report UI controls) in `static/finance-status.css`
- [X] T008 [P] [US3] Wire `.btn-print` click handlers to `window.print()` in `static/finance-status.js`

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Update UI tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T009 [P] Update `tests/test_finance_status_ui.py` to assert `#theme-toggle-btn`, `#print-summary-btn`, `#print-updater-btn`, `#print-config-btn` (ordered before their Refresh buttons), and tabular `#updater-allowed-mappings`
- [X] T010 [P] Update `docs/features.md` to document the tabular Allowed Mappings display, Dark/Light Mode toggle, and Print-to-PDF buttons across all 3 tabs
- [ ] T011 Run `python -m unittest discover -s tests` and validate against `specs/020-finance-ui-theme-print/quickstart.md`
