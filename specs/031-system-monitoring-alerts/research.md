# Research: System Monitoring Alerts & Configured Rules Summary

## 1. CPU Usage Measurement (`get_cpu_percent`)
- **Decision**: Read two `/proc/stat` `cpu` snapshots separated by `0.1`s to compute active CPU percentage `(1 - idle_delta / total_delta) * 100`, falling back safely to `None` if `/proc/stat` is unavailable (e.g., Windows/restricted hosts).
- **Rationale**: Requires zero third-party packages (`psutil` not needed, respecting Constitution Principle IV) and works natively on Android/Termux and Linux.

## 2. Reusing Fault-Isolated Alerting & Mandatory Shutdown
- **Decision**: Reuse `dispatch_alert()` and `execute_device_shutdown()` from `modules/battery_monitor.py` inside `modules/system_monitor.py`.
- **Rationale**: Guarantees identical `POST /api/alerts` persistence, `TELGRAM_BOT_ENABLE` gating, independent `try/except` fault isolation, and unconditional shutdown behavior without duplicating logic.

## 3. Configured Alert Rules Summary UI
- **Decision**: Render a static, compact, read-only `.card` section (`Configured Alert Rules`) directly above the `System & Application Alerts` `.card` inside `#tab-alerts` in `static/index.html`, reusing `.wifi-table`, `.alert-badge`, `.badge-warn`, and `.badge-error` CSS classes.
- **Rationale**: Matches existing dark/light theme variables automatically and keeps the rules summary zero-latency and read-only.
