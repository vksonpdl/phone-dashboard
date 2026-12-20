# Bug Fix: CPU Usage Mismatch Across UI Locations & Noisy Alert Sampling

- **Slug**: cpu-usage-mismatch
- **Fixed**: 2026-12-20T06:54:00+05:30
- **Assessment**: ./assessment.md
- **Status**: applied

## Summary

Aligned both UI CPU displays (`#sum-cpu-ram` and `#cpu-pct`), the `/api/v1/system` payload (`cpu.percent` and `device.cpu_percent`), and `system_monitor.py` alerts on a single smoothed, cached `/proc/stat` CPU calculation (`get_cpu_percent()`), and eliminated the duplicate `/api/v1/system` fetch on **System Overview** refreshes.

## Changes

| File | Change | Notes |
|------|--------|-------|
| `modules/system_info.py` | modified | Added thread-safe 1s-TTL incremental `/proc/stat` CPU sampler (`get_cpu_percent(sample_interval=1.0)`), `reset_cpu_cache()`, and single-sample reuse in `system_overview()` / `get_device(cpu_percent=...)` |
| `static/index.html` | modified | Shared `TAB_LOADERS.system()` `/api/v1/system` response with `refreshMotoSummary(sysData)` so `#sum-cpu-ram` and `#cpu-pct` always display the exact same value |
| `tests/test_system_info.py` | modified | Added `test_cpu_percent_consistency_across_system_overview_and_cache` and frontend payload-sharing assertion |

## Diff Highlights

- `modules/system_info.py`: `system_overview()` now calls `get_cpu_percent()` once and passes it to `get_device(cpu_percent=cpu_percent)`. `get_cpu_percent()` caches results for 1.0s and uses incremental `/proc/stat` deltas over elapsed time (>= 0.5s) instead of noisy 100ms blocking sleeps.
- `static/index.html`: `refreshActiveTab()` awaits `TAB_LOADERS.system()` and passes the returned `sysData` to `refreshMotoSummary(sysData)`.

## Tests Added or Updated

- `tests/test_system_info.py::TestSystemInfoPhoneIP::test_cpu_percent_consistency_across_system_overview_and_cache` — verifies `/proc/stat` delta accuracy, 1s cache consistency across back-to-back calls, and single-call parity between `data["cpu"]["percent"]` and `data["device"]["cpu_percent"]` on `/api/v1/system`.

## Local Verification

- Commands run: `C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_system_info tests.test_system_monitor tests.test_alerts -v` → **18/18 passed (`OK`)**.

## Deviations from Assessment

None.

## Follow-ups

- Run `/speckit-bug-test slug=cpu-usage-mismatch` to record formal verification.
