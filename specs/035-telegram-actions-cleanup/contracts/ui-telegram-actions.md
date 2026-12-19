# UI Contract: Telegram Actions Tab (`static/index.html`)

## Navigation Button
- Location: `<nav class="tabs">` in `static/index.html`
- Element: `<button class="tab-btn" data-tab="telegram-actions">Telegram Actions</button>`

## Tab Panel (`#tab-telegram-actions`)
- Class: `tab-panel`
- Contains:
  1. **Maintenance Rule Note**: Visible banner/note stating that any future addition, modification, or removal of Telegram bot commands, outbound alerts, or automated Telegram messages must also update the **Telegram Actions** tab in Patoli MotoHub-dashboard in the same change.
  2. **Bot Commands / Interactive Actions Card**:
     - States restriction: Active only when `TELGRAM_BOT_ENABLE` is enabled and restricted to `ALLOWED_USER_ID`.
     - Table columns: `Trigger / Command`, `Description`, `Expected Telegram Reply`.
     - Rows: `/start` & `/help`, `/download` / `Start Torrent Download` (and direct magnet links), `/status` / `Get Torrents Status`, `/delete` / `Delete Torrent`, `/deviceinfo` / `Get Device Info`, `/dbbackup` / `DB Backup`.
  3. **Automated Outbound Alerts & Notifications Card**:
     - Table columns: `Event / Alert`, `Severity`, `Trigger Condition`, `Telegram Message & System Action`.
     - Rows: `Application Startup`, `Torrent Download Completed`, `Low Battery Warning`, `Low Battery Critical`, `High Temperature`, `CPU / Memory Warning`, `CPU / Memory Critical`.

## Alerts Tab Update (`#tab-alerts`)
- `#configured-alert-rules` table removes the `Cloudflared Start/Stop Failures` row.
