# Research: Shared Dashboard Navigation Bar & Governance Rules

## 1. Shared Top Navigation Bar Layout & Styling
- **Decision**: Create a lightweight `static/shared-nav.css` stylesheet linked by both `static/index.html` and `static/finance-status.html`, and render `<nav class="global-nav" aria-label="Dashboards">` above `<header>` on both pages with links to **Patoli MotoHub** (`/`) and **Finance Status Tracker** (`/finance-status`), highlighting the active view via `.active` + `aria-current="page"`.
- **Rationale**: Using a single shared stylesheet avoids duplicating CSS across both dashboards and automatically adapts to each page's `--surface`, `--border`, `--text`, `--muted`, and `--accent` CSS variables in both Light Mode and Dark Mode. Placing it above `<header>` keeps the Finance header **Logout** button uncluttered and preserves existing tab navigation (`<nav class="tabs">`) inside each dashboard.

## 2. Authentication & Redirect Preservation
- **Decision**: Keep `/` public (`Login Required: No`) and `/finance-status` protected by `@login_required` (`Login Required: Yes`). Clicking `Finance Status Tracker` (`/finance-status`) from `/` while logged out naturally triggers Flask-Login's `302` redirect to `/login?next=/finance-status` and returns to `/finance-status` upon sign-in.
- **Rationale**: Standard `<a href="/finance-status">` links require zero client-side auth hacks and preserve browser navigation semantics.

## 3. Constitution Governance Rules
- **Decision**: Amend `.specify/memory/constitution.md` (`1.6.0` -> `1.7.0`) to add **Principle XII: New Dashboard Navigation & Telegram URL Registration**, mandating both (1) Shared Navigation Bar Inclusion across all dashboards and (2) Telegram Device Info Message URL Registration (`format_device_info()`).
- **Rationale**: Ensures every future dashboard is immediately discoverable in both the web UI and Telegram device info reports.
