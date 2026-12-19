# Implementation Plan: System Alerts Top-Offender Detection & Auto-Restart

**Branch**: `033-system-alerts-restart-offenders` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/033-system-alerts-restart-offenders/spec.md)
**Input**: Feature specification from `specs/033-system-alerts-restart-offenders/spec.md`

## Summary

Enhance `modules/system_monitor.py` and the **Configured Alert Rules** summary in `static/index.html`:
- **Top Offender Process Inspection (`get_top_offenders`)**: Uses stdlib `subprocess` (`ps -eo comm,pcpu,pmem --sort=-pcpu` with safe fallback) to identify the top 1–3 CPU/Memory-consuming apps/services (`name`, `%CPU`, `%MEM`) before alerting.
- **CPU / Memory Critical (`> 93%`, `ERROR`)**: Logs percentages, top 1–3 offenders, and a restarting notice via `dispatch_alert()`, then unconditionally executes `execute_device_restart()` (`SYSTEM_RESTART_CMD`, default `tsu -c 'reboot'`) even if DB or Telegram fails.
- **CPU / Memory Warning (`> 80%`, `WARN`)**: Logs percentages, top 1–3 offenders, and an updated warning that the system will automatically restart if usage exceeds `93%` (no restart/shutdown).
- **High Temperature (`>= 45°C`, `ERROR`)**: Updates message to state the device is restarting due to high temperature and unconditionally executes `execute_device_restart()`.
- **Configured Alert Rules Summary (`static/index.html`)**: Updates `High Temperature`, `CPU / Memory Warning`, and `CPU / Memory Critical` rows to reflect `> 93%` and **Auto-Restart**.

## Technical Context

**Language/Version**: Python 3.x (stdlib `subprocess`, `shlex`, `os`, `logging`) + Vanilla HTML
**Primary Dependencies**: Existing `modules/system_monitor.py`, `modules/battery_monitor.py` (`dispatch_alert`)
**Storage**: Reuses `alerts` PostgreSQL table via `POST /api/alerts`
**Testing**: `unittest` (`tests/test_system_monitor.py`, `tests/test_alerts.py`)
**Target Platform**: Android/Termux and Linux/Windows hosts
**Project Type**: Backend system monitor enhancement + static UI summary update
**Performance Goals**: Bounded `ps` process inspection (`timeout=3`s)
**Constraints**: Zero new third-party dependencies (Principle IV); mandatory restart never blocked by DB/Telegram/process-inspection errors
**Scale/Scope**: `modules/system_monitor.py`, `static/index.html`, `tests/`, `docs/`

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — contained within `modules/system_monitor.py`.
- **II. Lightweight Vanilla Frontend**: Pass — plain HTML table update in `static/index.html`.
- **III. Robust Error Resilience & Fallbacks**: Pass — safe `ps` fallback (`"unavailable"`) and unconditional restart in `finally`.
- **IV. Minimalist Dependency Policy**: Pass — uses stdlib `subprocess` (`ps`) rather than adding `psutil`.
- **V. Simplicity & Maintainability**: Pass — clean helper functions with dependency injection.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` updated.
- **VII–IX**: Pass — `dispatch_alert()` enforces Telegram gating and fault-isolated dual-channel alerting.

## Project Structure

### Documentation (this feature)

```text
specs/033-system-alerts-restart-offenders/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── system-alerts-restart-offenders.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
modules/
└── system_monitor.py       # Updated: get_top_offenders(), execute_device_restart(), 93% critical threshold, restarting notices

static/
└── index.html              # Updated: Configured Alert Rules table (Auto-Restart & > 93%)

tests/
├── test_system_monitor.py  # Updated: top 1-3 offenders, >93% ERROR + restart, >80% WARN + 93% notice, >=45°C restart
└── test_alerts.py          # Updated: assert Auto-Restart and > 93% in Configured Alert Rules
```
