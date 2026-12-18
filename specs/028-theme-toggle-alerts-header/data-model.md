# Data Model: Theme Toggle Consistency & Alerts Header Rename

No database schema or API data model changes are introduced by this feature.
- `alerts.created_at` and `sort_by=created_at` remain unchanged; only the UI column header label changes to `Generated At` (`GENERATED AT`).
- Browser `localStorage` stores `"dark"` or `"light"` under `motohub-theme` (and `financeStatusTheme` for backward compatibility).
