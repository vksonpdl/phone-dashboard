# API & Configuration Reference

Phone Dashboard serves a static frontend and RESTful JSON APIs on port `8080` (`0.0.0.0:8080` by default).

## HTTP Endpoints

### Dashboard UI

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/` | Serves `static/index.html` | `app.py` |

### System Info (`modules/system_info.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/system` | Returns `ram`, `storage` (list), `battery`, and `device` (including `phone_ip.ipv4` and `phone_ip.ipv6`). | `modules/system_info.py` |

### Wi-Fi & Devices (`modules/wifi.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/wifi` | Returns `wifi` connection status (`connected`, `ssid`, `rssi`, `ip_address`, `gateway`, `frequency_band`, `link_speed`, `connection_duration`) and `devices` list (`hostname`, `ip_address`, `mac_address`, `connection_duration`). | `modules/wifi.py` |

### Torrents (`modules/torrents.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/torrents` | Returns `{"ok": true, "raw": "...", "items": [...]}` or `{"ok": false, "error": "...", "raw": ""}` on error. | `modules/torrents.py` |
| `GET` | `/api/torrents/<int:torrent_id>/files` | Lists completed, wanted files for `torrent_id` (`id`, `name`, `size`, `url`). Returns `404`/`500`/`502`/`504` on error. | `modules/torrents.py` |
| `GET` | `/api/torrents/<int:torrent_id>/files/<int:file_index>` | Downloads the completed file as an attachment. Returns `404` if unavailable. | `modules/torrents.py` |

### Telegram Bot (`modules/telegram_bot.py`)

| Method | Path | Description | Source |
| --- | --- | --- | --- |
| `GET` | `/api/telegram/status` | Returns `{"running": true}` when the background polling thread has started. | `modules/telegram_bot.py` |

---

## Environment Variables

All four variables below are read at startup by `modules/telegram_bot.py` using `required_env(...)`. The application will raise `RuntimeError` if any are unset or if `ALLOWED_USER_ID` is not numeric.

| Variable | Required | Description | Example |
| --- | --- | --- | --- |
| `BOT_TOKEN` | Yes | Telegram Bot API token from `@BotFather`. | `123456:ABC-DEF...` |
| `ALLOWED_USER_ID` | Yes | Numeric Telegram user ID authorized to interact with the bot. | `123456789` |
| `DOWNLOAD_DIR` | Yes | Directory where Telegram-triggered torrent downloads are saved. | `/data/data/com.termux/files/home/downloads` |
| `TRANSMISSION_REMOTE` | Yes | Path or command name for `transmission-remote` used by the Telegram bot. | `/data/data/com.termux/files/usr/bin/transmission-remote` |

> **Note**: `modules/torrents.py` uses the constant `/data/data/com.termux/files/usr/bin/transmission-remote` for web API torrent queries.

---

## Security & Credential Handling

- **Never commit secrets**: Do not hardcode `BOT_TOKEN` or `ALLOWED_USER_ID` in source files or commit `.env*` files to version control.
- **Network exposure**: Because `app.py` binds to `0.0.0.0:8080` without web-level authentication, run the server only on trusted local/private networks and avoid port-forwarding it to the public internet.
