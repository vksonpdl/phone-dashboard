# Research: Telegram Cloudflare Quick Tunnel Management

## 1. Subprocess Output Capture & URL Extraction
- **Decision**: Launch `cloudflared` via `subprocess.Popen` with `stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1`, and read lines in a background reader thread using `re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", line)` until a URL is found, the process exits, or `startup_timeout` (`20`s) expires.
- **Rationale**: `cloudflared` logs the generated Quick Tunnel URL to stderr/stdout asynchronously while continuing to run; a dedicated reader thread avoids blocking `Popen` pipe buffers after startup.

## 2. Clean Replacement & 1-Hour Auto-Stop Timer
- **Decision**: Protect `_tunnel_proc` and `_auto_stop_timer` with a `threading.Lock`. Before starting a new tunnel, cancel `_auto_stop_timer` and `terminate()` (with `kill()` fallback) any running `_tunnel_proc`. Schedule a daemon `threading.Timer(3600, ...)` that stops the tunnel and optionally notifies `ALLOWED_USER_ID`.
- **Rationale**: Prevents orphaned `cloudflared` processes or stale timers firing on a newly started tunnel.

## 3. Single Telegram Error Reply + `WARN` DB Alert
- **Decision**: On start/stop failures, reply directly to `message.chat.id` on Telegram and persist a `WARN` alert via `modules.battery_monitor._persist_alert_via_api("WARN", ...)` inside `try/except Exception` (skipping `_send_telegram_alert` so no duplicate Telegram message is sent).
- **Rationale**: Matches the explicit error-handling requirement while reusing the existing `POST /api/alerts` persistence helper.
