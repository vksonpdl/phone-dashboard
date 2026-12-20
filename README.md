# Phone Dashboard

A lightweight, modular web dashboard for monitoring and controlling an Android phone (e.g., via Termux) from any browser on your local network, with optional remote control through a Telegram bot.

## Core Capabilities

- **System & Device Info**: RAM, storage volumes (including external SD cards), battery health/temperature/voltage, OS/kernel details, uptime, and dual-stack IPv4/IPv6 addresses.
- **Wi-Fi & Connected Devices**: Active Wi-Fi SSID, signal strength (RSSI), link speed, frequency band, gateway, connection duration, and nearby ARP/neighbor devices.
- **Torrent Management**: View active Transmission downloads, list completed files, and download completed files directly from the phone.
- **Telegram Bot Control**: Start magnet downloads, check torrent status, delete torrents, query device info, and download full PostgreSQL DB backups (`DB Backup`) remotely from Telegram. All active commands and automated outbound Telegram alerts are documented in the **Telegram Actions** tab of Patoli MotoHub-dashboard (any change to Telegram commands or automated messages must update that tab in the same change).
- **Monthly Financial Status Tracker**: Record (atomic batch), retrieve/filter, update, and delete monthly financial status snapshots backed by PostgreSQL, with a dedicated SPA UI at `/finance-status` (including **Summary**, **Finance Summary Updater**, **Config Mapping**, and **Prompts**).

## Request Sequence Flow

```mermaid
sequenceDiagram
    actor User
    participant Dashboard as Dashboard (app.py & UI)
    participant Module as Feature Module (modules/*.py)
    participant Source as Device / OS / External Service

    User->>Dashboard: Open UI (/) or request data (/api/*)
    Dashboard->>Module: Route to auto-discovered Blueprint
    alt Hardware, OS, or service available
        Module->>Source: Read /proc, /sys/class, getprop, dumpsys, or transmission-remote
        Source-->>Module: Live metrics or command output
        Module-->>Dashboard: JSON payload (live values)
    else Restricted / non-Android / service unreachable
        Module-->>Dashboard: JSON payload with safe fallback defaults or error status
    end
    Dashboard-->>User: Render dashboard view or file download
```

## Prerequisites

- **Python**: Python 3.x
- **Python Packages**: `flask`, `Flask-Login`, `Flask-WTF`, `pyTelegramBotAPI` (`telebot`), `psycopg[binary]` (for the PostgreSQL-backed Financial Status API), `pyzipper` (for AES-256 encrypted Telegram DB backup ZIPs), and `requests` (see `requirements.txt`)
- **Optional External Tools** (on target Android/Termux device):
  - `transmission-remote` (for torrent listing, file downloads, and Telegram torrent commands)
  - `pg_dump` (PostgreSQL client utility, for the Telegram **DB Backup** action)
  - Android/Linux utilities (`getprop`, `dumpsys`, `ip`, `/proc`, `/sys/class/power_supply/battery`)

## Quickstart

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables**:
   - **On Mobile (default)**: `TELGRAM_BOT_ENABLE` defaults to `true`, so no new flag is needed; set the Telegram bot and/or PostgreSQL variables below as needed.
   - **On Laptop (disable Telegram bot)**: Set `TELGRAM_BOT_ENABLE=false` so the Telegram bot does not start and Telegram credentials (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`) are not required.

   **Linux / macOS / Termux:**
   ```bash
   export BOT_TOKEN="your-telegram-bot-token"
   export ALLOWED_USER_ID="123456789"
   export DOWNLOAD_DIR="/path/to/downloads"
   export TRANSMISSION_REMOTE="/data/data/com.termux/files/usr/bin/transmission-remote"
   ```

   **Windows PowerShell (laptop mode without Telegram bot):**
   ```powershell
   $env:TELGRAM_BOT_ENABLE = "false"
   ```

3. **Start the dashboard**:
   ```bash
   python app.py
   ```

4. **Open in your browser**:
   - Main Dashboard (local): `http://localhost:8080`
   - Finance Status SPA (local): `http://localhost:8080/finance-status`
   - On your local network: `http://<phone-ip>:8080`

## Security & Network Exposure

- **Keep credentials out of version control**: Never commit `BOT_TOKEN`, `ALLOWED_USER_ID`, or `.env*` files. Store secrets only in environment variables or untracked local files (`.env*` is already listed in `.gitignore`).
- **Limit network exposure**: `app.py` binds to `0.0.0.0:8080` by default and has no built-in web authentication. Run the dashboard only on trusted local/private networks, and do not expose port `8080` directly to the public internet.

## Documentation

- [Features & Compatibility Guide](docs/features.md) — Detailed capabilities, UI behavior, and fallback handling in non-Android/restricted environments.
- [API & Configuration Reference](docs/api.md) — REST JSON endpoints, response behaviors, and environment variables.
- [Contributing & Governance Guide](docs/contributing.md) — Project layout, Blueprint auto-discovery, testing, and the mandatory documentation-review checklist.
