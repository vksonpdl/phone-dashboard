# Interface Contracts: Telegram Bot DB Backup Action

## 1. Telegram Bot Interface (`modules/telegram_bot.py`)

- **Menu Button**: `DB Backup` in `main_menu_keyboard()`.
- **Command**: `/dbbackup` registered in `bot.set_my_commands(...)`.
- **Authorization**: Strictly gated by `is_authorized(message)` (`ALLOWED_USER_ID`).
- **Behavior**:
  1. Sends a brief status message (`🗄️ Generating PostgreSQL backup...`).
  2. Invokes `create_database_backup_zip()` in `modules/db_backup.py`.
  3. Validates ZIP size `<= 50 * 1024 * 1024` bytes.
  4. Sends `YYYY-MM-DD-HH-MM-SS.zip` via `bot.send_document(...)`.
  5. On error (DB unavailable, `pg_dump` missing/failed, size > 50 MB, or Telegram send error), sends a clear error message to the chat.
  6. Always removes the temporary directory in `finally`.
