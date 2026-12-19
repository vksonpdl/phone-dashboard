# Contract: Telegram Cloudflare Quick Tunnel (`modules/cloudflared_tunnel.py`)

## `start_cloudflared_tunnel(startup_timeout=None, auto_stop_seconds=None, on_auto_stop=None)`
- Cancels any active `_auto_stop_timer` and terminates any running `_tunnel_proc`.
- Launches `[CLOUDFLARED_BIN, "tunnel", "--url", "http://localhost:8080", "--allowed-mail", CLOUDFLARED_ALLOWED_MAIL]`, raising `CloudflaredError` if `CLOUDFLARED_ALLOWED_MAIL` is unset/empty.
- Extracts `https://<subdomain>.trycloudflare.com` within `startup_timeout` seconds.
- On failure/timeout/missing binary: terminates any spawned process and raises `CloudflaredError(message)`.
- On success: schedules `threading.Timer(auto_stop_seconds, ...)` (calling `on_auto_stop(url)` if provided) and returns `url`.

## `stop_cloudflared_tunnel()`
- Checks if `_tunnel_proc` is running (`poll() is None`).
- If not running: cancels any stray timer and returns `False`.
- If running: cancels `_auto_stop_timer`, terminates (`kill()` fallback) `_tunnel_proc`, clears state, and returns `True`.

## Telegram Bot Handlers (`modules/telegram_bot.py`)
- `/startcloudflared` / `"Start cloudflared"` (authorized `ALLOWED_USER_ID` only):
  - Calls `start_cloudflared_tunnel(...)`, replies with generated URL + 1-hour auto-terminate note.
  - On `CloudflaredError` or unexpected exception: sends one Telegram error reply and persists `WARN` alert via `_persist_alert_via_api("WARN", ...)`.
- `/stopcloudflared` / `"Stop cloudflared"` (authorized `ALLOWED_USER_ID` only):
  - Calls `stop_cloudflared_tunnel()`, replies confirming stop or stating not currently running.
  - On exception: sends one Telegram error reply and persists `WARN` alert via `_persist_alert_via_api("WARN", ...)`.
