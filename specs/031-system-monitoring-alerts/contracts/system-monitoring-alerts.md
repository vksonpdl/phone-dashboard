# Contract: System Monitoring Alerts (`modules/system_monitor.py`)

## `check_temperature_and_alert(get_battery_fn=None, dispatch_fn=None, shutdown_fn=None, temp_threshold=None)`
- Reads `temp_c` from `get_battery_fn()`. Ignores `"N/A"`, `None`, or non-numeric values.
- If `temp_c >= temp_threshold` (default `45.0`): calls `dispatch_fn("ERROR", ...)` with current temperature and threshold, then unconditionally calls `shutdown_fn()`.

## `check_cpu_ram_and_alert(get_cpu_fn=None, get_ram_fn=None, dispatch_fn=None, shutdown_fn=None, warn_threshold=None, error_threshold=None)`
- Reads `cpu_pct` (`get_cpu_fn()`) and `ram_pct` (`get_ram_fn()["percent"]`).
- If any valid metric `> error_threshold` (default `90.0`): calls `dispatch_fn("ERROR", ...)` naming crossed metric(s) + percentage(s) + shutdown notice, then unconditionally calls `shutdown_fn()`.
- Else if any valid metric `> warn_threshold` (default `80.0`): if not `_resource_warn_sent`, sets `_resource_warn_sent = True` and calls `dispatch_fn("WARN", ...)` naming crossed metric(s) + percentage(s) (no shutdown).
- Else: resets `_resource_warn_sent = False`.

## UI Contract (`static/index.html` — `#tab-alerts`)
- Displays read-only **Configured Alert Rules** card above **System & Application Alerts** card with 6 rows (`Low Battery Warning`, `Low Battery Critical`, `High Temperature`, `CPU / Memory Warning`, `CPU / Memory Critical`, `Cloudflared Start/Stop Failures`) and columns `Alert Name`, `Alert Type`, `Trigger Condition / Threshold`, `Action Taken`.
