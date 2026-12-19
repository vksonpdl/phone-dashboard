# Data Model: Battery Monitoring Alerts & Auto-Shutdown

Reuses the existing PostgreSQL `alerts` table via `POST /api/alerts`.

## Runtime State (`modules/battery_monitor.py`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `_warn_sent` | `bool` | `False` | Tracks whether a `WARN` alert was already emitted for the current `< 35%` discharging episode; resets when `level >= 35` or `is_charging` is `True`. |
| `_monitor_lock` | `threading.Lock` | Lock | Single-instance guard for the background monitor thread. |
| `_monitor_thread` | `threading.Thread \| None` | `None` | Daemon thread polling `get_battery()` periodically. |
| `_stop_event` | `threading.Event` | unset | Allows clean shutdown in tests. |

## Environment Configuration

| Variable | Default | Description |
| :--- | :--- | :--- |
| `BATTERY_WARN_THRESHOLD` | `35` | Warning alert threshold (%). |
| `BATTERY_SHUTDOWN_THRESHOLD` | `25` | Critical alert + mandatory shutdown threshold (%). |
| `BATTERY_POLL_INTERVAL_SECONDS` | `60` | Polling interval in seconds. |
| `BATTERY_SHUTDOWN_CMD` | `su -c "reboot -p"` | Shell command executed for mandatory shutdown. |
| `ALERTS_API_URL` | `http://127.0.0.1:8080/api/alerts` | Internal URL for `POST /api/alerts`. |
| `API_KEY` | unset | Optional `X-API-Key` header sent to `POST /api/alerts`. |
