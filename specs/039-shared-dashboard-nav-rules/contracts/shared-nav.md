# UI Contract: Shared Top Navigation Bar

## Markup (present above `<header>` in `static/index.html` and `static/finance-status.html`)
- `<nav class="global-nav" aria-label="Dashboards">`
  - `<a class="global-nav-link" href="/">Patoli MotoHub</a>` (`active` + `aria-current="page"` on `/`)
  - `<a class="global-nav-link" href="/finance-status">Finance Status Tracker</a>` (`active` + `aria-current="page"` on `/finance-status`)

## Behavior
- Responsive flex-wrap layout on mobile screens (`< 480px`).
- Adapts to Light Mode and Dark Mode via existing CSS variables.
- Hidden in print media (`@media print`) so Finance PDF exports remain clean.
- Finance **Logout** button remains in the Finance `<header>` outside `.global-nav`.
