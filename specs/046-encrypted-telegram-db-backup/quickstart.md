# Quickstart Validation Guide: Encrypted Telegram DB Backup

## Prerequisites

Install dependencies including `pyzipper`:

```powershell
pip install -r requirements.txt
```

## Automated Validation

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_db_backup tests.test_telegram_actions_ui -v
```

Expected outcomes:
- Extracting the generated `.zip` without a password or with a wrong password fails.
- Extracting with `FINANCE_API_TOKEN` restores `backup_*.sql`, `backup_summary.txt`, and `restore_guide.txt` intact.
- Missing/empty `FINANCE_API_TOKEN` raises `DatabaseBackupError` before packaging and notifies Telegram without sending any document.
- Temporary directory is cleaned up on both success and upload failure, and no token value appears in Telegram captions/messages.
