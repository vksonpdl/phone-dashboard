# Data Model: System Monitoring Alerts & Configured Rules Summary

Reuses the existing PostgreSQL `alerts` table via `POST /api/alerts`.

## Runtime State (`modules/system_monitor.py`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `_resource_warn_sent` | `bool` | `False` | Suppresses duplicate `WARN` alerts while CPU/RAM remains in `(80%, 90%]`; resets when both `<= 80%`. |
| `_monitor_lock` | `threading.Lock` | Lock | Single-instance guard for system monitor thread. |
| `_monitor_thread` | `threading.Thread \| None` | `None` | Daemon thread polling temperature, CPU, and RAM. |
| `_stop_event` | `threading.Event` | unset | Allows clean shutdown in tests. |

## Environment Configuration
| Variable | Default | Description |
| :--- | :--- | :--- |
| `TEMP_SHUTDOWN_THRESHOLD_C` | `45` | High temperature `ERROR` + shutdown cutoff (°C). |
| `RESOURCE_WARN_THRESHOLD` | `80` | CPU/RAM `WARN` threshold (%). |
| `RESOURCE_ERROR_THRESHOLD` | `90` | CPU/RAM `ERROR` + shutdown threshold (%). |
| `SYSTEM_POLL_INTERVAL_SECONDS` | `60` | Polling interval in seconds. |
