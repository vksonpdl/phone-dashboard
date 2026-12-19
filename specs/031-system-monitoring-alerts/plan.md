# Implementation Plan: System Monitoring Alerts & Configured Rules Summary

**Branch**: `031-system-monitoring-alerts` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/031-system-monitoring-alerts/spec.md)
**Input**: Feature specification from `specs/031-system-monitoring-alerts/spec.md`

## Summary

Add three system monitoring alerts in `modules/system_monitor.py` (reusing `dispatch_alert` and `execute_device_shutdown` from `modules/battery_monitor.py`, and `get_battery`, `get_ram`, and a new `get_cpu_percent` helper in `modules/system_info.py`) and add a compact, read-only **Configured Alert Rules** summary card above the **System & Application Alerts** table in the **Alerts** tab of **Patoli MotoHub-dashboard** (`static/index.html`, `static/style.css`):
- **High Temperature (`ERROR` at `>= 45°C`)**: Dual-channel `ERROR` alert + mandatory device shutdown even if DB or Telegram fails.
- **CPU / Memory Warning (`WARN` at `> 80%`, `<= 90%`)**: Dual-channel `WARN` alert naming crossed metric(s) and percentage(s), no shutdown, with hysteresis until recovery `<= 80%`.
- **CPU / Memory Critical (`ERROR` at `> 90%`)**: Dual-channel `ERROR` alert naming crossed metric(s) and percentage(s) + mandatory device shutdown even if DB or Telegram fails.
- **Configured Alert Rules Summary**: Read-only table above **System & Application Alerts** in `static/index.html` listing all 6 active rules (`Alert Name`, `Alert Type` badge, `Trigger Condition / Threshold`, `Action Taken`) with Dark/Light mode support.

## Technical Context

**Language/Version**: Python 3.x (stdlib `threading`, `time`, `os`, `logging`) + Vanilla HTML/CSS
**Primary Dependencies**: Existing `modules/system_info.py`, `modules/battery_monitor.py` (`dispatch_alert`, `execute_device_shutdown`)
**Storage**: Reuses `alerts` PostgreSQL table via `POST /api/alerts`
**Testing**: `unittest` (`tests/test_system_monitor.py`, `tests/test_alerts.py`)
**Target Platform**: Android/Termux and Linux/Windows hosts
**Project Type**: Backend system monitor + Vanilla HTML/CSS UI enhancement
**Performance Goals**: Non-blocking daemon thread using `threading.Event.wait(poll_interval_seconds=60)`
**Constraints**: Zero new external dependencies; mandatory shutdowns never blocked by DB/Telegram errors; `"N/A"` temperature fallback ignored
**Scale/Scope**: 1 backend monitor module + 1 CPU helper + static UI table + unit tests

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — isolated in `modules/system_monitor.py`, reusing `modules/battery_monitor.py` and `modules/system_info.py`.
- **II. Lightweight Vanilla Frontend**: Pass — plain HTML/CSS card in `static/index.html` and `static/style.css`.
- **III. Robust Error Resilience & Fallbacks**: Pass — safe `/proc/stat` fallback and `"N/A"` temperature ignore guard.
- **IV. Minimalist Dependency Policy**: Pass — Python stdlib only.
- **V. Simplicity & Maintainability**: Pass — reuses `dispatch_alert()` and `execute_device_shutdown()`.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` and `docs/contributing.md` updated.
- **VII. Telegram Feature Gating**: Pass — `dispatch_alert()` skips Telegram when `TELGRAM_BOT_ENABLE=false`.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: N/A — new UI section is read-only.
- **IX. Dual-Channel Alerting & Fault Isolation**: Pass — `dispatch_alert()` isolates DB and Telegram channels; mandatory shutdowns execute unconditionally.

## Project Structure

### Documentation (this feature)

```text
specs/031-system-monitoring-alerts/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── system-monitoring-alerts.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
app.py                      # Updated: start_system_monitor() on startup
modules/
├── system_info.py          # Updated: add get_cpu_percent() with safe fallback
└── system_monitor.py       # New: temperature (>=45°C) and CPU/RAM (>80% WARN, >90% ERROR) monitoring + daemon loop

static/
├── index.html              # Updated: read-only Configured Alert Rules card above System & Application Alerts
└── style.css               # Updated: compact rules card & badge alignment styles

tests/
├── test_system_monitor.py  # New: unit tests for >=45°C, >80% WARN, >90% ERROR, mandatory shutdown resilience, "N/A" guard
└── test_alerts.py          # Updated: assert Configured Alert Rules summary renders above System & Application Alerts with all 6 rules
```
