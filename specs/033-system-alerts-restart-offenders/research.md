# Research: System Alerts Top-Offender Detection & Auto-Restart

## 1. Top Offender Process Inspection
- **Decision**: Use Python stdlib `subprocess.run(["ps", "-eo", "comm,pcpu,pmem", "--sort=-pcpu"], capture_output=True, text=True, timeout=3)` (with fallback to `ps -eo comm,pcpu,pmem` if `--sort` is unsupported on BusyBox/Toybox `ps`), parsing and sorting rows in Python by `max(pcpu, pmem)` descending to return the top 1–3 entries (`name`, `cpu`, `mem`).
- **Rationale**: Zero external dependencies (Constitution Principle IV) and works across Linux and Android/Termux `ps` implementations, with a safe `"Top offenders: unavailable"` fallback on Windows or restricted shells.

## 2. Device Restart Command
- **Decision**: Add `execute_device_restart()` using `SYSTEM_RESTART_CMD` (default `"tsu -c 'reboot'"`), executed unconditionally in `finally` for `>= 45°C` and `> 93%` CPU/RAM.
- **Rationale**: Keeps `Low Battery Critical` (`< 25%`) on `execute_device_shutdown()` while switching thermal and CPU/RAM critical handlers to restart.
