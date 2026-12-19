# Research: System Overview Storage & CPU Cards

## 1. Storage Volume Filtering
- **Decision**: Remove `("System Data", "/data")` from `targets` in `modules/system_info.py:get_storage()`, keeping `("Internal Storage", "/data/media/0")` and external SD cards under `/storage/`.
- **Rationale**: Eliminates `System Data` cleanly from both the API payload and the UI while preserving external MicroSD detection if present.

## 2. CPU Telemetry in `/api/system`
- **Decision**: Reuse `get_cpu_percent()` in `modules/system_info.py` and expose `"cpu": {"percent": get_cpu_percent()}` in `system_overview()`.
- **Rationale**: Reuses the existing `/proc/stat` sampler without duplicating code; returns `None` safely on non-Linux hosts so the UI renders `"N/A"` with a `0%` gauge.
