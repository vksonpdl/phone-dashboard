# Quickstart Validation: Telegram Bot DB Backup Action

## 1. Automated Unit Tests

Run from repository root:
```powershell
python -m unittest discover -s tests
```
Expected: All unit tests pass, including `tests/test_db_backup.py` and `tests/test_telegram_bot.py`.

## 2. Live Telegram Bot Verification

1. Ensure PostgreSQL is running and `pg_dump` is available in `PATH`.
2. Start the app (`python app.py`) with Telegram env vars configured.
3. Send `/start` or tap **DB Backup** (or send `/dbbackup`) from `ALLOWED_USER_ID`.
4. Verify you receive `YYYY-MM-DD-HH-MM-SS.zip` as a document attachment containing the `.sql` dump, `backup_summary.txt`, and `restore_guide.txt`, and verify no temporary `db_backup_*` directories remain on disk.
