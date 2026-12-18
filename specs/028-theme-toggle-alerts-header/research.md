# Research: Theme Toggle Consistency & Alerts Header Rename

## 1. Theme Toggle Alignment
- **Decision**: Update `#theme-toggle-btn` in `static/finance-status.html` and `static/finance-status.js` to use `title="Toggle Dark/Light Mode"`, `"🌙 Dark"` / `"☀️ Light"` text matching `static/index.html`, and shared `localStorage` key synchronization (`motohub-theme` + `financeStatusTheme`).
- **Rationale**: Both dashboards share the same origin; syncing both keys ensures switching between `/` and `/finance-status` preserves the user's selected theme.

## 2. Alerts Column Header Rename
- **Decision**: Change `{ key: "created_at", label: "Created At" }` to `{ key: "created_at", label: "Generated At" }` in `static/index.html` (`renderAlertsTable`), which renders uppercase `GENERATED AT` via `.wifi-table th { text-transform: uppercase; }`.
- **Rationale**: Keeps the backend `created_at` column and API `sort_by=created_at` parameter intact while updating the UI label cleanly.
