# Data Model: Encrypted Telegram DB Backup Archive

- **Secret Input**: `FINANCE_API_TOKEN` read from `os.environ.get("FINANCE_API_TOKEN", "").strip()` at runtime. Must be non-empty.
- **Archive Contents** (inside password-protected `YYYY-MM-DD-HH-MM-SS.zip`):
  - `backup_YYYY-MM-DD-HH-MM-SS.sql` (plain SQL dump)
  - `backup_summary.txt` (database metadata & row counts)
  - `restore_guide.txt` (step-by-step restore instructions noting `FINANCE_API_TOKEN` decryption)
- **Lifecycle**: Created in `tempfile.mkdtemp(prefix="db_backup_")`, uploaded via `bot.send_document(...)`, and deleted immediately via `cleanup_backup_dir(temp_dir)` in `finally`.
