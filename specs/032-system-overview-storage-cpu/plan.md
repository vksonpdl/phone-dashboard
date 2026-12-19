# Implementation Plan: System Overview Storage & CPU Cards

**Branch**: `032-system-overview-storage-cpu` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/032-system-overview-storage-cpu/spec.md)
**Input**: Feature specification from `specs/032-system-overview-storage-cpu/spec.md`

## Summary

Update the **System Overview** tab in **Patoli MotoHub-dashboard** (`static/index.html`) and `/api/system` (`modules/system_info.py`):
- **Storage Card Update**: Remove `("System Data", "/data")` from `get_storage()` in `modules/system_info.py`, and update the Storage card in `static/index.html` to **Internal Storage** matching the exact **Memory (RAM)** card structure (`metric-big` percentage, `progress-bg`/`progress-fill` bar, and Used / Available / Total GB rows, plus any optional external SD card volumes).
- **CPU Usage Card Addition**: Include `"cpu": {"percent": get_cpu_percent()}` in `/api/system`, and add a **CPU Usage** card in `static/index.html` matching **Memory (RAM)** (`metric-big` percentage + `progress-bg`/`progress-fill` bar, with `"N/A"` / `0%` fallback when unavailable).
- **Theme Consistency**: Both cards reuse `.card`, `.metric-big`, `.progress-bg`, `.progress-fill`, and `.kv-row` CSS classes so Dark Mode / Light Mode works automatically.

## Technical Context

**Language/Version**: Python 3.x (Flask) + Vanilla HTML/CSS/JS
**Primary Dependencies**: Existing `modules/system_info.py` (`get_storage`, `get_cpu_percent`)
**Storage**: N/A (live telemetry only)
**Testing**: `unittest` (`tests/test_system_info.py`)
**Target Platform**: Android/Termux and Linux/Windows hosts
**Project Type**: Backend `/api/system` update + Vanilla HTML/JS UI update
**Performance Goals**: Non-blocking refresh matching existing `TAB_LOADERS.system`
**Constraints**: Zero new external dependencies; safe fallbacks when `/data/media/0` or `/proc/stat` is unavailable
**Scale/Scope**: `modules/system_info.py`, `static/index.html`, `tests/test_system_info.py`, `docs/`

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — changes stay within `modules/system_info.py`.
- **II. Lightweight Vanilla Frontend**: Pass — plain HTML/JS inside `static/index.html`.
- **III. Robust Error Resilience & Fallbacks**: Pass — safe `0` / `N/A` fallbacks when `/data/media/0` or `/proc/stat` is unavailable.
- **IV. Minimalist Dependency Policy**: Pass — zero new dependencies.
- **V. Simplicity & Maintainability**: Pass — reuses existing `get_cpu_percent()` and `.card` / `.progress-bg` styles.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` and `docs/api.md` updated.
- **VII–IX**: N/A.

## Project Structure

### Documentation (this feature)

```text
specs/032-system-overview-storage-cpu/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
modules/
└── system_info.py       # Updated: remove System Data from get_storage(), add cpu.percent to /api/system

static/
└── index.html           # Updated: Internal Storage card & CPU Usage card matching Memory (RAM) style

tests/
└── test_system_info.py  # Updated: verify no System Data, cpu.percent in /api/system, and UI card markup
```
