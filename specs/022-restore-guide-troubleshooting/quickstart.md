# Quickstart Validation: Restore Guide Restrict Troubleshooting

## 1. Automated Unit Tests

Run from repository root:
```powershell
python -m unittest discover -s tests
```
Expected: `tests/test_db_backup.py` passes, verifying the **Troubleshooting** section at the end of `restore_guide.txt` with dynamic `backup_YYYY-MM-DD-HH-MM-SS.sql` and exact `grep -vE '^\\(un)?restrict '` commands.
