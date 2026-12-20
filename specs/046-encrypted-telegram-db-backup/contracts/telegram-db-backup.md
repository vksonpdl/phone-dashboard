# Contract: Telegram DB Backup (`/dbbackup` / `DB Backup`)

- **Authorization**: `ALLOWED_USER_ID` only, when `TELGRAM_BOT_ENABLE=true`.
- **Missing/Empty `FINANCE_API_TOKEN`**:
  - Does NOT create or send any ZIP file.
  - Replies in Telegram: `❌ DB Backup failed:\nFINANCE_API_TOKEN is not configured. Set FINANCE_API_TOKEN in the environment to encrypt DB backups.`
- **Configured `FINANCE_API_TOKEN`**:
  - Sends encrypted `.zip` document via `bot.send_document(...)`.
  - Caption: `✅ Encrypted PostgreSQL backup \`<zip_name>\` (encrypted with \`FINANCE_API_TOKEN\`).` (never includes the token value).
  - Deletes temporary dump directory in `finally` regardless of upload success or failure.
