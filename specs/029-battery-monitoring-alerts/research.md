# Research: Battery Monitoring Alerts & Auto-Shutdown

## 1. Internal `POST /api/alerts` Call
- **Decision**: Dispatch `POST /api/alerts` using Python stdlib `urllib.request.urlopen` targeting `http://127.0.0.1:<PORT>/api/alerts` (default `8080`, configurable via `ALERTS_API_URL`) with `Content-Type: application/json` and `X-API-Key` header (when `API_KEY` is set in `os.environ`).
- **Rationale**: Exercises the exact `POST /api/alerts` contract required by Constitution Principle IX without adding `requests` as a dependency.

## 2. Fault Isolation & Mandatory Shutdown
- **Decision**: Execute `persist_fn()` and `notify_fn()` in separate `try ... except Exception` blocks inside `dispatch_alert()`, and execute `shutdown_fn()` unconditionally afterward whenever `level < 25`.
- **Rationale**: Guarantees a failure in PostgreSQL/HTTP or Telegram API never prevents the other channel or blocks device shutdown.

## 3. Non-Android Fallback & Charging Guard
- **Decision**: Skip alerting/shutdown whenever `status == "Unknown"` or `is_charging` is `True` or `level` is not a valid integer in `0..100`.
- **Rationale**: `modules/system_info.py:get_battery()` returns `level="0"` and `status="Unknown"` on hosts without `/sys/class/power_supply/battery`; ignoring `"Unknown"` prevents false shutdowns on desktops.

## 4. Shutdown Command Configuration
- **Decision**: Default shutdown command to `su -c "reboot -p"` (standard rooted Termux/Android poweroff) overridable via `BATTERY_SHUTDOWN_CMD` environment variable.
- **Rationale**: Works out-of-the-box on Android/Termux while remaining safe and configurable across environments.
