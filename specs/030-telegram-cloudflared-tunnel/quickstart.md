# Quickstart: Telegram Cloudflare Quick Tunnel Management

## Prerequisites
- `cloudflared` installed on `PATH` (or `CLOUDFLARED_BIN` set).
- `BOT_TOKEN` and `ALLOWED_USER_ID` configured, with `TELGRAM_BOT_ENABLE` enabled (`true`).

## Telegram Usage
- Send `/startcloudflared` or tap **Start cloudflared** to launch the tunnel and receive the `trycloudflare.com` URL (auto-stops after 1 hour).
- Send `/stopcloudflared` or tap **Stop cloudflared** to terminate the active tunnel early.

## Verifying with Unit Tests
```powershell
python -m unittest tests.test_cloudflared_tunnel -v
```
