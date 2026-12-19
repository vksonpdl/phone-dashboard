# Data Model: System Overview Storage & CPU Cards

## `/api/system` Response Additions/Updates

```json
{
  "cpu": { "percent": 24.5 },
  "ram": { "total_gb": 8.0, "used_gb": 4.2, "avail_gb": 3.8, "percent": 52.5 },
  "storage": [
    { "name": "Internal Storage", "total_gb": 110.0, "used_gb": 55.0, "free_gb": 55.0, "percent": 50.0 }
  ],
  "battery": { ... },
  "device": { ... }
}
```
- `storage` no longer includes `"System Data"`.
- `cpu.percent` is a `float` (`0.0..100.0`) or `null` when `/proc/stat` is unavailable.
