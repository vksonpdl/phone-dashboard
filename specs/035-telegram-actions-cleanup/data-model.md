# Data Model: Telegram Actions Tab & Cloudflared Cleanup

No new database tables or persisted entities are introduced in this feature.

## UI Reference Structures (Read-Only in `static/index.html`)

1. **Bot Command / Interactive Action Entry**:
   - `Command / Trigger`: Slash command(s), reply-keyboard button label(s), or pattern trigger (e.g., `/deviceinfo` / `Get Device Info`).
   - `Access & Gating`: Restricted to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled.
   - `Description`: Purpose and behavior of the command.
   - `Expected Telegram Reply`: Format and content of the bot's reply.

2. **Automated Outbound Alert / Notification Entry**:
   - `Event / Alert Name`: Human-readable name (e.g., `Application Startup`, `Low Battery Critical`).
   - `Severity / Type`: `INFO` (notification), `WARN`, or `ERROR` badge.
   - `Trigger Condition`: Threshold or lifecycle event that triggers the message.
   - `Message Content & Power Action`: Summary of the Telegram message and whether a device **Auto-Restart** or **Auto-Shutdown** follows (`None`, `Auto-Restart`, or `Auto-Shutdown`).

## Removed Entities / Rules
- Removed `Cloudflared Start/Stop Failures` (`WARN`) from the **Configured Alert Rules** table in `tab-alerts`.
- Removed `cloudflared` tunnel runtime state (`_process`, `_auto_stop_timer`, `CloudflaredError`) by deleting `modules/cloudflared_tunnel.py`.
