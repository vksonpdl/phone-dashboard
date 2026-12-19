# Data Model: System Alerts Top-Offender Detection & Auto-Restart

Reuses the existing `alerts` PostgreSQL table via `POST /api/alerts`.

## Environment Configuration Updates (`modules/system_monitor.py`)
| Variable | Default | Description |
| :--- | :--- | :--- |
| `RESOURCE_ERROR_THRESHOLD` | `93` | CPU/RAM critical threshold (`> 93%`) triggering `ERROR` + restart. |
| `RESOURCE_WARN_THRESHOLD` | `80` | CPU/RAM warning threshold (`> 80%`) triggering `WARN`. |
| `SYSTEM_RESTART_CMD` | `tsu -c 'reboot'` | Shell command executed for mandatory device restart. |
