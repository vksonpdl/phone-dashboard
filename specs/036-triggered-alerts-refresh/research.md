# Research: Triggered Alerts Tab & Auto-Refresh Countdown

## 1. Alerts Tab Renaming, Reordering & Rules Removal
- **Decision**: In `static/index.html`, remove `<div id="configured-alert-rules" class="card rules-card">...</div>` from `#tab-alerts`, rename the navigation button text from `Alerts` to `Triggered Alerts`, and move `<button class="tab-btn" data-tab="triggered-alerts">` (or keep `data-tab="alerts"` with visible label `Triggered Alerts`) immediately after `<button class="tab-btn" data-tab="telegram-actions">Telegram Actions</button>`.
- **Rationale**: Keeping `data-tab="alerts"` and `id="tab-alerts"` preserves all existing JS (`TAB_LOADERS.alerts`, `loadAlerts()`) and test selectors without unnecessary churn, while updating the visible label to **Triggered Alerts** and moving the button immediately after **Telegram Actions**.
- **Alternatives considered**: Renaming `data-tab="alerts"` to `data-tab="triggered-alerts"` — unnecessary internal churn since `TAB_LOADERS.alerts` and existing alert tests use `data-tab="alerts"` / `id="tab-alerts"`.

## 2. Default Auto-Refresh Interval & Countdown Progress Bar
- **Decision**:
  - Change `<option value="10000">` (remove `selected`) and add `selected` to `<option value="30000">30s</option>`, and initialize `let refreshMs = 30000;`.
  - Add a sleek visual progress bar (`#refresh-progress-track` / `#refresh-progress-bar`) in the header area below the header content, driven by `requestAnimationFrame` + `performance.now()` from `100%` down to `0%` over `refreshMs` milliseconds.
  - Reset the countdown whenever `resetTimer()` runs (initial load, tab switch, interval dropdown change, manual `#refresh-now` click, and each automatic refresh cycle). When `refreshMs === 0` (`Off`), stop the animation and set width to `0%`.
- **Rationale**: `requestAnimationFrame` stays synchronized with `setInterval` without CSS animation restart hacks, handles arbitrary interval changes (`5s`, `10s`, `30s`, `60s`, `Off`), and uses CSS variables (`--accent`, `--border`) for automatic Light/Dark Mode support.
- **Alternatives considered**: Pure CSS `@keyframes` — requires forced DOM reflow (`offsetWidth`) to restart cleanly on manual refresh and cannot easily pause/reset cleanly on `Off`.
