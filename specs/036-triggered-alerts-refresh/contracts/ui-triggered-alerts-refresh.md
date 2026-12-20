# UI Contract: Triggered Alerts Tab & Refresh Countdown (`static/index.html`)

## Navigation Tabs (`<nav class="tabs">`)
1. `System Overview`
2. `Torrent Status`
3. `Wi-Fi Dashboard`
4. `Telegram Actions`
5. `Triggered Alerts`

## Alerts Panel (`#tab-alerts`)
- `#configured-alert-rules` block is **removed**.
- Retains the **System & Application Alerts** card (table, sorting, pagination, `Clear All`, row `Delete`, and confirmation modal).

## Header Auto-Refresh Controls (`<header>`)
- `#refresh-select`: `<option value="30000" selected>30s</option>` is the default selected option.
- `#refresh-progress-track` / `#refresh-progress-bar`: Full-width subtle progress bar at the bottom of `<header>` showing countdown progress (`100%` down to `0%`) for active intervals, resetting on automatic/manual refresh and interval changes, and `0%` when `Off` (`0`) is selected.
