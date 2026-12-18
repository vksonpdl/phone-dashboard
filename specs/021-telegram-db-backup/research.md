# Research: Telegram Bot DB Backup Action

## Decision 1: Plain SQL `pg_dump` Format

- **Decision**: Use `pg_dump --format=plain --no-owner --no-privileges --clean --if-exists` producing `<timestamp>.sql`.
- **Rationale**: Plain SQL `.sql` dumps are human-readable, portable across PostgreSQL versions and hosting providers, and restore cleanly into any fresh database using `psql -d <new_db> -f <dump>.sql` without role/ownership mismatches.
- **Alternatives Considered**: Custom archive format (`-Fc` / `.dump`). Rejected because plain SQL requires only `psql` and avoids role/ownership friction when restoring to a new instance.

## Decision 2: Connection Reuse & Credential Safety

- **Decision**: Reuse `modules/financial_status.py` connection resolution (`FINANCIAL_DB_URL`, `DATABASE_URL`, or `PGHOST`/`PGPORT`/`PGDATABASE`/`PGUSER`/`PGPASSWORD`) and pass credentials to `pg_dump` via subprocess environment (`PGPASSWORD`), never via CLI arguments and never logged or written into `backup_summary.txt` or `restore_guide.txt`.
- **Rationale**: Avoids duplicating DB configuration logic and prevents credential leakage in process listings or archive files.
- **Alternatives Considered**: Passing connection string with password on `pg_dump` CLI. Rejected for security hygiene.
