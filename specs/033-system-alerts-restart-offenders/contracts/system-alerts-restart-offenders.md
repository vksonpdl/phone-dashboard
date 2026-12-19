# Contract: System Alerts Top-Offender & Restart (`modules/system_monitor.py`)

## `get_top_offenders(limit=3)`
- Inspects running processes via `ps`, returning up to `limit` (1–3) top CPU/Memory consumers formatted with process name, `%CPU`, and `%MEM`, or `[]` on error/unavailable `ps`.

## `execute_device_restart()`
- Executes `SYSTEM_RESTART_CMD` (default `tsu -c 'reboot'`) inside `try/except Exception` logging gracefully.

## `check_temperature_and_alert(..., restart_fn=None, temp_threshold=None)`
- At `temp_c >= 45°C`: dispatches `ERROR` stating the device is restarting due to high temperature, then calls `restart_fn()` unconditionally.

## `check_cpu_ram_and_alert(..., top_offenders_fn=None, restart_fn=None, warn_threshold=80, error_threshold=93)`
- At `> 93%`: dispatches `ERROR` with percentages, top 1–3 offenders, and restarting notice, then calls `restart_fn()` unconditionally.
- At `> 80%` (`<= 93%`): dispatches `WARN` with percentages, top 1–3 offenders, and notice that the system will auto-restart above `93%` (no restart/shutdown).
