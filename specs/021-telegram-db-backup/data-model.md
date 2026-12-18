# Data Model: Telegram Bot DB Backup Action

## Backup Archive (`YYYY-MM-DD-HH-MM-SS.zip`)

1. **`backup_YYYY-MM-DD-HH-MM-SS.sql`**: Full PostgreSQL plain SQL dump (`pg_dump --format=plain --no-owner --no-privileges --clean --if-exists`).
2. **`backup_summary.txt`**:
   - Backup Timestamp (`YYYY-MM-DD HH:MM:SS`)
   - Database Name (`current_database()`)
   - Schema Name (`current_schema()`)
   - PostgreSQL Version (`version()`)
   - Dump Format (`Plain SQL (pg_dump)`)
   - Table Record Counts (`<table_name>: <count>` for every base table in the schema)
3. **`restore_guide.txt`**:
   - Prerequisites (`psql` / PostgreSQL client installed)
   - Step 1: Extract `YYYY-MM-DD-HH-MM-SS.zip`
   - Step 2: Create a new target database (`createdb` / `CREATE DATABASE`)
   - Step 3: Restore the `.sql` dump (`psql -h <host> -U <user> -d <new_db> -f <dump>.sql`)
   - Step 4: Verify restored tables & row counts against `backup_summary.txt`
