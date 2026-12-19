# Research: Telegram Actions Tab & Cloudflared Cleanup

## 1. Cloudflared Removal Scope
- **Decision**: Delete `modules/cloudflared_tunnel.py` and `tests/test_cloudflared_tunnel.py`, remove all cloudflared imports/handlers/keyboard buttons/helpers from `modules/telegram_bot.py`, remove the `Cloudflared Start/Stop Failures` row from `static/index.html`, update `tests/test_alerts.py` (remove assertion for the removed row) and `tests/test_system_monitor.py` (replace `cloudflared` mock process name with a standard process name like `ffmpeg`), and remove `cloudflared` references from `docs/features.md` and `docs/contributing.md`.
- **Rationale**: Ensures zero active `cloudflared` code, handlers, UI entries, or documentation references remain, while leaving historical `specs/030-telegram-cloudflared-tunnel/` untouched as an archive.
- **Alternatives considered**: Keeping `modules/cloudflared_tunnel.py` unimported — rejected because the user explicitly requested removing all subprocess management code, timers, and associated `WARN` alerts.

## 2. Telegram Actions Tab Architecture
- **Decision**: Add a read-only `<button class="tab-btn" data-tab="telegram-actions">Telegram Actions</button>` and corresponding `<section id="tab-telegram-actions" class="tab-panel">` directly in `static/index.html`, reusing existing `.card`, `.table-scroll`, `.wifi-table`, `.rules-table`, `.alert-badge`, and Light/Dark mode CSS variables in `static/style.css`.
- **Rationale**: Follows Constitution Principle II (Lightweight Vanilla Frontend) and matches the existing `Configured Alert Rules` read-only card in `tab-alerts`. No new backend endpoints or JS build steps are needed, and the existing tab-switching listener in `static/index.html` automatically handles `.tab-btn` / `#tab-<data-tab>` activation.
- **Alternatives considered**: Serving JSON from a new `/api/telegram/actions` endpoint — rejected as unnecessary complexity (YAGNI, Principle V) for static reference documentation that lives in `static/index.html`.

## 3. Complete Inventory of Active Telegram Functionality
- **Bot Commands / Interactive Actions** (restricted to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled):
  1. `/start` or `/help`: Registers Telegram native command menu and sends welcome message with main reply keyboard.
  2. `/download` or `Start Torrent Download` (plus direct `magnet:?xt=...` message): Prompts for or parses magnet link and adds torrent via `transmission-remote`.
  3. `/status` or `Get Torrents Status`: Replies with formatted active/queued torrents list.
  4. `/delete` or `Delete Torrent`: Prompts for numeric torrent ID and removes torrent + downloaded data.
  5. `/deviceinfo` or `Get Device Info`: Replies with Device & Network (model, Android/kernel, uptime, IPv4/IPv6), Battery, Storage, RAM, CPU usage %, and Dashboard URLs (`Device Monitor`, `Finance Status Tracker`).
  6. `/dbbackup` or `DB Backup`: Creates PostgreSQL dump + summary + restore guide ZIP (<= 50 MB) and sends it as a document attachment.
- **Automated Outbound Alerts & Notifications** (dispatched to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled):
  1. **Application Startup Notification**: On Flask startup (`INFO` / informational), sends `🚀 Application Started` followed by full Device Info (including CPU usage). No reboot/shutdown.
  2. **Torrent Download Completed**: When a monitored torrent reaches 100% (`INFO` / notification), sends `Download Completed`, torrent/file name, and human-readable size. No reboot/shutdown.
  3. **Low Battery Warning (`WARN`)**: Triggered when battery < 35%. Sends `[WARN]` alert warning that device will shut down at 25%. No reboot/shutdown.
  4. **Low Battery Critical (`ERROR`)**: Triggered when battery < 25%. Sends `[ERROR]` alert and executes mandatory **Auto-Shutdown**.
  5. **High Temperature (`ERROR`)**: Triggered when battery/device temperature >= 45°C. Sends `[ERROR]` alert and executes mandatory **Auto-Restart**.
  6. **CPU / Memory Warning (`WARN`)**: Triggered when CPU or RAM > 80%. Sends `[WARN]` alert with current % and top 1–3 offending processes, warning of auto-restart above 93%. No reboot/shutdown.
  7. **CPU / Memory Critical (`ERROR`)**: Triggered when CPU or RAM > 93%. Sends `[ERROR]` alert with current % and top 1–3 offending processes, and executes mandatory **Auto-Restart**.

## 4. Constitution & Documentation Synchronization Rule
- **Decision**: Amend `.specify/memory/constitution.md` (bump version `1.4.0` -> `1.5.0` with Sync Impact Report) to add a dedicated clause/principle (**X. Telegram Actions Tab Synchronization** or explicit extension under Principle VI) and document the rule in `README.md`, `docs/features.md`, `docs/contributing.md`, a comment in `modules/telegram_bot.py`, and a visible note banner on the **Telegram Actions** tab itself.
- **Rationale**: Satisfies FR-007 and FR-008 across governance, developer docs, code comments, and UI.
