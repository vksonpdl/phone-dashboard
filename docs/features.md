# Features & Compatibility Guide

This guide describes every user-facing capability in Phone Dashboard, how it behaves on a target Android/Termux device, and what fallbacks apply in restricted or non-Android environments. For endpoint paths and environment variables, see [API & Configuration Reference](api.md).

## 1. System & Device Info (`modules/system_info.py`)

Displays real-time device health and resource utilization:

- **RAM**: Total, used, available (GB), and usage percentage parsed from `/proc/meminfo`.
- **Storage**: Disk usage (total, used, free, percent) for Internal Storage (`/data/media/0`), System Data (`/data`), and auto-detected external SD cards mounted under `/storage/` (entries containing `-`, excluding `emulated` and `self`).
- **Battery**: Charge percentage (`capacity`), charging status (`status`, `is_charging`), temperature in °C (`temp` / 10), voltage in V (`voltage_now` / 1,000,000), and health from `/sys/class/power_supply/battery/`.
- **Device & Phone IP**:
  - Model, manufacturer, and Android version via `getprop`.
  - Kernel release via `os.uname().release`.
  - Uptime (`Xh Ym`) parsed from `/proc/uptime`.
  - Dual-stack IPv4 and IPv6 addresses (`phone_ip.ipv4`, `phone_ip.ipv6`) determined via UDP socket probe (`10.255.255.255:1`) with host-interface enumeration fallback.

### Fallbacks

- If `/proc/meminfo` is unavailable, RAM values default to `0`.
- If `/data/media/0` or `/data` do not exist, those volumes are omitted from the storage list.
- If `/sys/class/power_supply/battery` files are missing, `level` defaults to `"0"`, `status` to `"Unknown"`, `temp_c` / `voltage_v` to `"N/A"` (or `0.0`), and `health` to `"Good"`.
- If `getprop` is unavailable, `model` defaults to `"Android Device"`, `manufacturer` to `"Unknown"`, and `android_version` to `"12"`.

---

## 2. Wi-Fi & Connected Devices (`modules/wifi.py`)

Monitors active Wi-Fi connection quality and nearby network peers:

- **Wi-Fi Status**:
  - Connection state, SSID, RSSI (`dBm`), link speed (`Mbps`), and frequency band (`2.4 GHz` or `5 GHz`) parsed from `dumpsys wifi`.
  - Local IPv4 address via outbound socket check (`8.8.8.8:80`) and default gateway via `ip route` (falling back to `route -n`).
  - Interface link speed fallback from `/sys/class/net/wlan0/speed` or `wlan1/speed`.
  - Connection duration derived from `/proc/uptime`.
- **Connected Devices**:
  - Discovers local network peers from `/proc/net/arp` (with reverse-DNS hostname lookup) and `ip neigh`, deduplicated by IP address.

### Fallbacks

- When `dumpsys wifi` is unavailable (e.g., non-Android host or restricted Termux permissions) but an active network route exists, `ssid` falls back to `"Connected Wi-Fi"` and `rssi`/`frequency_band` remain `"N/A"`.
- When disconnected or offline, `connected` is `false`, `ssid` is `"Disconnected"`, and `devices` returns `[]` if ARP/neighbor tables are unavailable.

---

## 3. Torrent Management (`modules/torrents.py`)

Integrates with `transmission-remote` (`/data/data/com.termux/files/usr/bin/transmission-remote` by default) to inspect and download torrents:

- **Torrent List**: Parses `transmission-remote -l` into structured items (`id`, `done`, `have`, `eta`, `up`, `down`, `ratio`, `status`, `name`) alongside raw output.
- **Completed File Listing**: Queries `transmission-remote -t <id> -i` and `-if` to list completed, wanted files (`done == 100%` and `wanted == True`) that exist on disk.
- **Direct File Download**: Streams completed files to the browser as attachments while validating relative paths against directory traversal.

### Fallbacks

- If `transmission-remote` is missing, times out (5s), or the daemon is unreachable, `/api/torrents` returns `{"ok": false, "error": "...", "raw": ""}` instead of crashing.
- Completed-file endpoints return structured JSON errors with HTTP `404`, `500`, `502`, or `504` status codes when files or the daemon are unavailable.

---

## 4. Telegram Bot Control (`modules/telegram_bot.py`)

Runs a background Telegram polling thread (started automatically when `app.py` imports `modules/telegram_bot.py`) restricted to a single `ALLOWED_USER_ID`:

- **Commands & Menu Buttons**:
  - `/start` or `/help`: Registers Telegram command menu and displays the reply keyboard.
  - `/download` or **Start Torrent Download**: Prompts for a `magnet:?xt=...` link (also accepts magnet links pasted directly) and starts the download via `TRANSMISSION_REMOTE -a <magnet> -w <DOWNLOAD_DIR>`.
  - `/status` or **Get Torrents Status**: Formats active/queued torrents from `TRANSMISSION_REMOTE -l`.
  - `/delete` or **Delete Torrent**: Prompts for a numeric torrent ID and runs `TRANSMISSION_REMOTE -t <id> --remove-and-delete`.
  - `/deviceinfo` or **Get Device Info**: Sends a formatted summary of device IP, model, Android/kernel version, uptime, battery, storage, and RAM.
- **Web Status Endpoint**: Exposes `/api/telegram/status` returning `{"running": true/false}`.

### Fallbacks & Startup Behavior

- Messages from any user ID other than `ALLOWED_USER_ID` are silently ignored.
- All four environment variables (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`) are required at import time; if any are missing, `app.py` startup will fail with a `RuntimeError`.

---

## Environment Compatibility & Troubleshooting

| Symptom | Likely Cause | Resolution |
| --- | --- | --- |
| `RuntimeError: Required environment variable ... is not set` on startup | Missing `BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, or `TRANSMISSION_REMOTE` | Export all 4 environment variables before running `python app.py` (see [API & Configuration Reference](api.md)). |
| Hardware metrics show `N/A`, `Unknown`, or `0` | Running on desktop/non-Android OS or restricted sandbox without `/proc`, `/sys/class`, or `getprop` | Expected fallback behavior; dashboard remains functional. |
| Torrent list shows `"transmission-remote binary not found"` or daemon unreachable | Transmission daemon not running or `transmission-remote` path differs | Start `transmission-daemon` on the device and verify `transmission-remote` is installed. |
| Wi-Fi SSID shows `"Connected Wi-Fi"` instead of actual SSID | `dumpsys wifi` requires elevated/ADB permissions on some Android versions | Expected fallback when `dumpsys wifi` is inaccessible. |
