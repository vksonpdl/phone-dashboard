# Phase 0 Research: Encrypted Telegram DB Backup Archive

## Decisions

### 1. AES-256 ZIP Encryption via `pyzipper` (+ `7z`/`zip` CLI Fallback)
- **Decision**: Use `pyzipper.AESZipFile(..., compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES)` with `zf.setpassword(password.encode("utf-8"))` as the primary encryption mechanism, with optional fallback to `7z` (`a -tzip -p<password> -mem=AES256`) or `zip` (`-j -P <password>`) if `pyzipper` is not installed. Raise `DatabaseBackupError` if none are available.
- **Rationale**: Python's stdlib `zipfile` only supports decryption, not encrypted ZIP creation. `pyzipper` works identically on Windows and Termux/Android, uses strong AES-256 encryption (`WZ_AES`), and standard tools (7-Zip, WinRAR, macOS/Linux unzip with AES support, `pyzipper`) extract it cleanly with `FINANCE_API_TOKEN`.

### 2. Fail-Safe `FINANCE_API_TOKEN` Validation Before Any Packaging or Upload
- **Decision**: Read `password = os.environ.get("FINANCE_API_TOKEN", "").strip()` at execution time inside `create_database_backup_zip()` (and validate early before `_run_pg_dump` / temp file creation). If empty, raise `DatabaseBackupError("FINANCE_API_TOKEN is not configured; cannot create encrypted DB backup.")`.
- **Rationale**: Prevents running `pg_dump` or creating any unencrypted dump/ZIP when the encryption secret is missing, and causes `handle_db_backup` to notify the user cleanly in Telegram without sending any file.

### 3. Secret Hygiene & Cleanup
- **Decision**: Never include `password` in error messages, logs, `backup_summary.txt`, `restore_guide.txt`, or Telegram captions (only reference the env var name `FINANCE_API_TOKEN`). Always delete `temp_dir` (containing `.sql`, `.txt`, and `.zip`) in `try...finally` in both `create_database_backup_zip()` (on error) and `handle_db_backup()` (after upload completes or fails).
- **Rationale**: Zero secret leakage and zero leftover unencrypted SQL dumps on disk.
