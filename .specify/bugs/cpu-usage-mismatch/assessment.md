# Bug Assessment: CPU Usage Mismatch Across UI Locations & Noisy Alert Sampling

- **Slug**: cpu-usage-mismatch
- **Created**: 2026-12-20T06:51:00+05:30
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: high

## Report (verbatim or summarized)

In the Patoli MotoHub Dashboard, CPU usage is displayed in two locations — the CPU & RAM section (global summary strip shared across all dashboard tabs) and the System Overview tab — and the reported percentages do not match. Additionally, there is an active CPU usage alert configured in the system (`>80%` WARN, `>93%` ERROR + restart). Task: trace both UI locations and the CPU alert rule, determine which calculation is accurate, and align all three on the same accurate CPU percentage.

## Symptom

The global **CPU & RAM** summary card (`#sum-cpu-ram`) and the **System Overview** CPU card (`#cpu-pct`) display different CPU usage percentages on the same refresh cycle, and the CPU monitor evaluates an overly short 100ms `/proc/stat` sample that can spike independently of the UI readings.

## Reproduction

1. Open Patoli MotoHub (`/`) on the **System Overview** tab.
2. Observe `#sum-cpu-ram` in the top summary strip and `#cpu-pct` in the **System Overview** tab during a refresh cycle.
3. Notice `refreshActiveTab()` triggers two separate `GET /api/v1/system` requests (`refreshMotoSummary()` and `TAB_LOADERS.system()`), each taking its own 100ms `/proc/stat` sample (`get_cpu_percent(sample_interval=0.1)`), causing the two displayed percentages to diverge.

## Suspected Code Paths

- `static/index.html:786-805` — `refreshActiveTab()` invokes `refreshMotoSummary()` and `TAB_LOADERS.system()` independently, causing two separate `GET /api/v1/system` fetches per refresh.
- `static/index.html:767-777` — `refreshMotoSummary()` updates `#sum-cpu-ram` from its own `/api/v1/system` response.
- `static/index.html:318-325` — `TAB_LOADERS.system()` updates `#cpu-pct` from a second `/api/v1/system` response.
- `modules/system_info.py:152-161` — `system_overview()` calls `get_cpu_percent()` twice per HTTP request (directly for `cpu.percent` and again inside `get_device()` for `device.cpu_percent`).
- `modules/system_info.py:175-191` — `get_cpu_percent(sample_interval=0.1)` measures a noisy 100ms `/proc/stat` window on every call.
- `modules/system_monitor.py:150,174` — `check_cpu_ram_and_alert()` calls `get_cpu_percent()` directly, inheriting the noisy 100ms window for `>80%` WARN and `>93%` ERROR + restart alerts.

## Root Cause Hypothesis

Confidence: **high**. Kernel `/proc/stat` (`1 - idle_delta / total_delta`) is the accurate OS-level CPU metric, but three issues cause mismatch and jitter: (1) `get_cpu_percent(sample_interval=0.1)` uses a 100ms blocking window that amplifies transient scheduler/request spikes, (2) `system_overview()` samples `/proc/stat` twice per request, and (3) `static/index.html` fires two independent `/api/v1/system` requests per refresh cycle (`refreshMotoSummary()` and `TAB_LOADERS.system()`).

## Proposed Remediation

**Preferred**:
1. In `modules/system_info.py`, compute CPU usage from `/proc/stat` deltas over a proper ~1.0s window using a thread-safe cached/incremental sampler (keeping `last_sample` / `last_percent` with a short TTL such as 1.0s, falling back to a single clean delta when uncached) so `get_cpu_percent()` is accurate, smooth, and consistent across concurrent callers, and have `system_overview()` pass/reuse a single `cpu_percent` value for both `cpu.percent` and `device.cpu_percent`.
2. In `static/index.html`, share the single `GET /api/v1/system` payload between `refreshMotoSummary(sys)` and `TAB_LOADERS.system(sys)` whenever `activeTab === "system"` so `#sum-cpu-ram` and `#cpu-pct` are guaranteed to render the exact same percentage.
3. Keep `modules/system_monitor.py` evaluating `get_cpu_percent()` so CPU alerts (`>80%` WARN, `>93%` ERROR + restart) use the exact same accurate, smoothed `/proc/stat` metric.

**Alternatives**:
- Increase `sample_interval` to `1.0` without caching and share only the frontend fetch — still blocks HTTP handlers for 1s+ and still lets `get_device()` vs `system_overview()` differ unless deduplicated.

**Files likely to change**:
- `modules/system_info.py`
- `static/index.html`
- `tests/test_system_info.py`
- `tests/test_system_monitor.py`

**Tests to add or update**:
- Assert `GET /api/v1/system` returns identical `cpu.percent` and `device.cpu_percent` from a single sample.
- Assert `get_cpu_percent()` computes accurate `/proc/stat` delta without noisy double-sampling when called back-to-back within the cache window.
- Assert `static/index.html` shares the `/api/v1/system` payload between `refreshMotoSummary` and `TAB_LOADERS.system`.

## Risks & Considerations

- Caching `get_cpu_percent()` with a 1s TTL could affect unit tests that mock `_read_proc_stat_cpu` if cache state leaks across tests; provide a `reset_cpu_cache()` helper (or only cache when `sample_interval` is default and reset in tests) to keep tests deterministic.

## Open Questions

None.
