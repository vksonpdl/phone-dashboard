# Data Model: Telegram Cloudflare Quick Tunnel Management

Reuses the existing `alerts` PostgreSQL table (`alert_type = "WARN"`) for failure logging. Runtime tunnel state is held in memory in `modules/cloudflared_tunnel.py`.

## Runtime State (`modules/cloudflared_tunnel.py`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `_tunnel_lock` | `threading.Lock` | Lock | Synchronizes tunnel start, stop, replacement, and timer callbacks. |
| `_tunnel_proc` | `subprocess.Popen \| None` | `None` | Active `cloudflared` background process handle. |
| `_auto_stop_timer` | `threading.Timer \| None` | `None` | Active 1-hour (`3600`s) auto-termination timer. |
| `_tunnel_url` | `str \| None` | `None` | Extracted `https://<subdomain>.trycloudflare.com` URL for the active tunnel. |

## Environment Configuration
| Variable | Default | Description |
| :--- | :--- | :--- |
| `CLOUDFLARED_ALLOWED_MAIL` | Required | Email address passed to `cloudflared --allowed-mail` (never hardcoded). |
| `CLOUDFLARED_BIN` | `cloudflared` | Path or binary name for `cloudflared`. |
| `CLOUDFLARED_AUTO_STOP_SECONDS` | `3600` | Auto-termination duration in seconds (1 hour). |
| `CLOUDFLARED_STARTUP_TIMEOUT` | `20` | Seconds to wait for `trycloudflare.com` URL extraction. |
