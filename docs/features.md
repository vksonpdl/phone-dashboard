# Features & Compatibility Guide

This guide describes every user-facing capability in Phone Dashboard, how it behaves on a target Android/Termux device, and what fallbacks apply in restricted or non-Android environments. For endpoint paths and environment variables, see [API & Configuration Reference](api.md).

## 1. System & Device Info (`modules/system_info.py`)

Displays real-time device health and resource utilization:

- **CPU Usage**: Live CPU usage percentage from `/proc/stat` (with safe `None` / `N/A` fallback when unavailable).
- **RAM**: Total, used, available (GB), and usage percentage parsed from `/proc/meminfo`.
- **Internal Storage**: Disk usage (total, used, free, percent) for Internal Storage (`/data/media/0`), and auto-detected external SD cards mounted under `/storage/` (entries containing `-`, excluding `emulated` and `self`).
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
  - `/deviceinfo` or **Get Device Info**: Sends a formatted summary of device IP, model, Android/kernel version, uptime, battery, storage, RAM, CPU usage, and clickable **Dashboard URLs** (`Device Monitor` at `http://<CurrentIP>:8080` and `Finance Status Tracker` at `http://<CurrentIP>:8080/finance-status`). Also sent automatically once on application startup when `TELGRAM_BOT_ENABLE` is enabled (with graceful error logging).
  - `/dbbackup` or **DB Backup**: Generates a full PostgreSQL plain-SQL dump (`pg_dump`), packages it with `backup_summary.txt` (timestamp, database/schema, PostgreSQL version, per-table record counts, dump format) and `restore_guide.txt` (including `\restrict` troubleshooting for older `psql` clients) into `YYYY-MM-DD-HH-MM-SS.zip`, validates Telegram's 50 MB limit, sends it as a document attachment, reports errors gracefully, and cleans up temporary files.
- **Telegram Actions Tab (`static/index.html`)**: Patoli MotoHub-dashboard includes a dedicated **Telegram Actions** tab documenting all active Bot Commands / Interactive Actions and Automated Outbound Alerts & Notifications. Any addition, modification, or removal of Telegram bot commands, outbound alerts, or automated Telegram messages must also update this tab in the same change.
- **Torrent Completion Notifications (`modules/torrent_notifier.py`)**: Monitors `transmission-remote -l` in a background daemon thread when Telegram is enabled, baselining pre-existing completed downloads on startup and sending a one-time Telegram message to `ALLOWED_USER_ID` with `"Download Completed"`, the torrent/file name, and human-readable file size when a download finishes (logging any Telegram/Transmission errors gracefully).
- **Web Status Endpoint**: Exposes `/api/v1/telegram/status` returning `{"running": true/false}`.

### Fallbacks & Startup Behavior

- Messages from any user ID other than `ALLOWED_USER_ID` are silently ignored.
- `TELGRAM_BOT_ENABLE` defaults to `true` (so mobile deployments require no extra flag). Setting `TELGRAM_BOT_ENABLE=false` (case-insensitive, or `0`/`no`/`off`) disables the Telegram bot listener and the torrent completion notification monitor, and skips requiring `BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, and `TRANSMISSION_REMOTE` (ideal when running on a laptop).
- When `TELGRAM_BOT_ENABLE` is enabled (`true` or unset), all four Telegram environment variables are required at startup.

---

## 5. Monthly Financial Status Tracker (`modules/financial_status.py`)

Provides a RESTful API backed by PostgreSQL for recording, filtering, updating, and deleting monthly financial snapshots:

- **Atomic Batch Creation**: `POST /api/v1/financial-status` accepts a non-empty JSON list of snapshots (`yearMonth`, `typeOfFund`, `assetClassType`, signed integer `financialStatus` supporting negative values for debts). All items are validated and inserted in a single all-or-nothing transaction.
- **Uniqueness & Seeded Lookups**: Enforces uniqueness per `(yearMonth, typeOfFund, assetClassType)`, validates against 6 predefined fund types (`Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, `Retirement Fund`), active `asset_class_type` entries (`is_active`), and the `fund_asset_mapping` table (seeded with 16 allowed `(type_of_fund, asset_class_type)` pairs; invalid or inactive combinations are rejected on `POST /api/v1/financial-status`).
- **Audit Timestamps**: Preserves `createdDateTime` and refreshes `lastUpdatedTime` on updates.
- **Finance Status SPA (`/finance-status`)**: Shares the responsive top navigation bar (`static/shared-nav.css`) with the main Patoli MotoHub dashboard (`/`) for seamless switching. Protected by browser session authentication (`Flask-Login`, redirecting unauthenticated browser requests to `/login?next=/finance-status`), while Finance APIs (`/api/v1/financial-status*`, `/api/v1/prompts*`) support dual authentication via `@finance_auth_required` (`Authorization: Bearer <FINANCE_API_TOKEN>` for direct API clients, or `Flask-Login` session + `X-CSRFToken` header for browser calls; `401` JSON when unauthenticated). Includes a header **Logout** button (`POST /logout`) that invalidates the session and returns to the public dashboard (`/`). Standalone four-tab single-page app (`modules/finance_status_ui.py` + `static/finance-status.{html,css,js}`) with a header **Dark Mode / Light Mode** toggle (persisted in `localStorage`) and a **Print** button immediately to the left of **Refresh** on every tab for clean PDF export, featuring:
  - **Summary** (renamed from **Index / Summary**): Displays Net Worth, Gross Assets, Total Liabilities, two side-by-side 50:50 allocation donut charts above a full-width **Fund-Type Progress Over Time** chart, a **Fund-Type Progress** table (with a pinned **Total** row), and an **Asset Class Breakdown** table (with a pinned **Total** row; both tables support ascending/descending click sorting across all text and numeric columns):
  - **Gold Purchase**: Positioned immediately after **Summary**, secured under the same `@login_required` + `@finance_auth_required` controls. Includes a **Scheme Summary** card (`Scheme ID`, `Store Location`, `Scheme Code`, `Start Date`) with a single compact **Edit** toggle (`Save`/`Cancel` + confirmation popup) and a **Gold Purchase Details** CRUD table (`#`, `Purchase Date`, `Purchase Amount`, `Purchase Mode`, `Gold Rate (Per Gram)`, auto-calculated or manually editable `Weight (g)`, and `Payment Status` badges, with confirmation popups on Add, Update, and Delete).
    - **Fund Type Allocation (Round Donut)**: Shows positive fund-type allocation shares for the selected month (excluding non-positive categories with a note) and supports hover/click slice inspection.
    - **Asset Class Type Allocation (Round Donut)**: Shows positive asset-class allocation shares for the selected month (excluding non-positive categories with a note) and supports hover/click slice inspection.
    - **Fund-Type Progress Over Time**: Spans the full row directly below both allocation charts, plotting each `Type of Fund`'s monthly `Current Status` up to the selected **Period** dropdown value across a selectable time range (`Last 1 Year` default, `2 Years`, `3 Years`, `5 Years`, `10 Years`, `Complete`), showing missing months as line gaps (`"Missing"` on hover/click).
  - **Finance Summary Updater**: Features a global **Period (Year-Month)** dropdown (current `YYYY-MM` combined with all distinct `year_month` values from `financial_status`, deduplicated and sorted descending, defaulting to the current `YYYY-MM`), a clean tabular **"Allowed Type of Fund - Asset Class / Type mapping"** reference section above **Add New Record**, a dynamically filtered **Add New Record** form (`POST /api/v1/financial-status`) that only offers active mapped `(Type of Fund, Asset Class / Type)` combinations not yet recorded for the selected Period (and disables with an explanatory message when all allowed combinations exist), a period-filtered **Records Table** with inline **Edit** (`PUT /api/v1/financial-status/<id>`) and **Delete** (`DELETE /api/v1/financial-status/<id>`) actions, and an in-page **Confirm / Cancel** confirmation popup before executing Add Record, Edit Save, or Delete actions.
  - **Config Mapping**: Displays all configured mappings (active and inactive), lets users add a new `Asset Class / Type` mapped to one or more `Type of Fund` categories (`POST /api/v1/financial-status/mappings`), and provides **Soft Delete** and **Re-activate** controls (`PATCH /api/v1/financial-status/asset-classes/<id>/status`) to toggle `asset_class_type.is_active` without deleting historical records.
  - **Prompts**: Stores, displays, and manages reusable multi-line prompts backed by the PostgreSQL `prompts` table (`/api/v1/prompts`), preserving newlines, indentation, and bullet points (`white-space: pre-wrap`), with a one-click **Copy** button, multi-line `<textarea>` authoring/editing, and **Confirm / Cancel** confirmation popups before Insert, Update, and Delete actions.

### Fallbacks

- Database configuration and schema initialization happen lazily on the first Financial Status request. If PostgreSQL environment variables are missing, `psycopg` is not installed, or the database is unreachable, other dashboard modules remain operational and Financial Status endpoints return `503 Service Unavailable`.

---

## 6. Alerts Management (`modules/alerts.py`)

Provides a PostgreSQL-backed alerts log (`alerts` table) and the **Triggered Alerts** tab (positioned after **Telegram Actions**) in **Patoli MotoHub-dashboard** (`static/index.html`, with a 30s default auto-refresh and countdown progress bar):

- **Severity Levels & Multi-Line Messages**: Supports `INFO`, `WARN`, and `ERROR` alerts with color-coded badges and preserved newlines for long multi-line messages.
- **Server-Side Sorting & Pagination**: `GET /api/v1/alerts` defaults to `created_at desc` and supports sorting by `alert_type`, `created_at` (displayed as **GENERATED AT**), or `alert_message` (`asc`/`desc`) and pagination (`page`, `page_size` / `limit`). Clicking any table header toggles sort order, displays an active sort indicator, and resets to page 1.
- **Theme & Confirmation Controls**: Includes a header Dark Mode / Light Mode toggle across **Patoli MotoHub-dashboard**, a clean `"No alerts found"` empty state, and **Confirm / Cancel** confirmation popups before row **Delete** or **Clear All** actions.
- **Authentication**: Protects `/api/v1/alerts` endpoints via Google OAuth session or `X-API-Key` header when auth is configured.
- **Battery Monitoring Alerts (`modules/battery_monitor.py`)**: Periodically checks battery telemetry (`get_battery()`) when valid and discharging (ignoring `status == "Unknown"` and charging states):
  - **Low Battery Warning (`WARN` `< 35%`)**: Persists a `WARN` alert via `POST /api/v1/alerts` and notifies `ALLOWED_USER_ID` on Telegram (when `TELGRAM_BOT_ENABLE` is enabled) with current battery percentage and a `25%` auto-shutdown warning (with duplicate suppression until recovery).
  - **Critical Low Battery Shutdown (`ERROR` `< 25%`)**: Independently attempts `POST /api/v1/alerts` (`ERROR`) and Telegram shutdown notification, then mandatorily executes the device shutdown command even if DB or Telegram fails.
- **System Monitoring Alerts (`modules/system_monitor.py`) & Configured Rules Summary**:
  - **High Temperature (`ERROR` `>= 45°C`)**: Sends `ERROR` alert (DB + Telegram when enabled) and executes mandatory device restart even if DB/Telegram fails (ignoring `"N/A"` fallback).
  - **CPU / Memory Warning (`WARN` `> 80%`)**: Identifies top 1–3 offending processes (`name`, `%CPU`, `%MEM`), sends `WARN` alert naming crossed metric(s), percentage(s), and `> 93%` auto-restart notice with no restart/shutdown.
  - **CPU / Memory Critical (`ERROR` `> 93%`)**: Identifies top 1–3 offending processes, sends `ERROR` alert naming crossed metric(s), percentage(s), and restarting notice, and executes mandatory device restart even if DB/Telegram fails.

---

## Environment Compatibility & Troubleshooting

| Symptom | Likely Cause | Resolution |
| --- | --- | --- |
| `RuntimeError: Required environment variable ... is not set` on startup | Missing `BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, or `TRANSMISSION_REMOTE` | Export all 4 environment variables before running `python app.py` (see [API & Configuration Reference](api.md)). |
| Hardware metrics show `N/A`, `Unknown`, or `0` | Running on desktop/non-Android OS or restricted sandbox without `/proc`, `/sys/class`, or `getprop` | Expected fallback behavior; dashboard remains functional. |
| Torrent list shows `"transmission-remote binary not found"` or daemon unreachable | Transmission daemon not running or `transmission-remote` path differs | Start `transmission-daemon` on the device and verify `transmission-remote` is installed. |
| Wi-Fi SSID shows `"Connected Wi-Fi"` instead of actual SSID | `dumpsys wifi` requires elevated/ADB permissions on some Android versions | Expected fallback when `dumpsys wifi` is inaccessible. |
