# Data Model: Triggered Alerts Tab & Auto-Refresh Countdown

No backend database tables or API schemas are modified.

## UI State & Elements (`static/index.html`)

1. **Navigation Tab Order**:
   - `System Overview` (`data-tab="system"`)
   - `Torrent Status` (`data-tab="torrents"`)
   - `Wi-Fi Dashboard` (`data-tab="wifi"`)
   - `Telegram Actions` (`data-tab="telegram-actions"`)
   - `Triggered Alerts` (`data-tab="alerts"`)

2. **Auto-Refresh State**:
   - `refreshMs`: Integer milliseconds (`5000`, `10000`, `30000` default, `60000`, `0` for Off).
   - `refreshCycleStart`: Timestamp (`performance.now()`) marking the start of the active countdown cycle.
   - `refreshProgressBar` (`#refresh-progress-bar`): Width `100%` → `0%` during active cycle; `0%` when `refreshMs === 0`.
