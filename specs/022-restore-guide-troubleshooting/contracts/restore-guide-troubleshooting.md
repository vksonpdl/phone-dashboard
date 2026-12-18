# Interface Contracts: Restore Guide Restrict Troubleshooting

## `restore_guide.txt` Troubleshooting Section

Appended at the end of `restore_guide.txt` inside `YYYY-MM-DD-HH-MM-SS.zip`:

- **Error**: `psql:<dump_filename>: error: invalid command \restrict`
- **Cause**: PostgreSQL version mismatch (`pg_dump` newer than `psql`, emitting `\restrict` and `\unrestrict` meta-commands)
- **Fix (Option 1 - Clean file and restore)**:
  `grep -vE '^\\(un)?restrict ' <dump_filename> > backup_clean.sql`
  `psql -U <username> -d <new_database_name> -f backup_clean.sql`
- **Fix (Option 2 - One-liner pipe without creating an extra file)**:
  `grep -vE '^\\(un)?restrict ' <dump_filename> | psql -U <username> -d <new_database_name>`
- **Alternative**: Upgrade the local `psql` client to match the PostgreSQL version used to create the backup.
