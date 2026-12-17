# Research: Monthly Financial Status Tracker API

**Feature**: `006-monthly-financial-status` | **Date**: 2026-12-17

## Decisions

### 1. PostgreSQL Client Library in Python/Flask
- **Decision**: Use `psycopg` (`psycopg[binary]`, PostgreSQL DB-API 2.0 driver) inside `modules/financial_status.py`.
- **Rationale**: User clarification (`Q1 -> B`) selected implementing the feature as a Python/Flask Blueprint in this repository connected to PostgreSQL. Python's standard library does not include a PostgreSQL driver; `psycopg` provides native parameterized queries, explicit transaction context managers (`with conn.transaction():`) for atomic all-or-nothing batch `POST` operations, and clean exception classes (`psycopg.errors.UniqueViolation`) for `409 Conflict` detection.
- **Alternatives considered**:
  - `sqlite3` (stdlib): Rejected because the user explicitly chose PostgreSQL (`Q1 -> B`).
  - `SQLAlchemy`: Rejected to avoid heavy ORM dependencies under Constitution Principle IV; raw parameterized SQL with `psycopg` keeps dependencies minimal.

### 2. JDBC URL Compatibility for `SPRING_DATASOURCE_SAVIGS_URL`
- **Decision**: Read `SPRING_DATASOURCE_SAVIGS_URL`, `SPRING_DATASOURCE_USERNAME`, and `SPRING_DATASOURCE_PASSWORD` from `os.environ` (with optional `DATABASE_URL` fallback). If the URL starts with `jdbc:postgresql://`, normalize it to `postgresql://` before passing it to `psycopg.connect()`.
- **Rationale**: Preserves 100% compatibility with the exact environment variable names specified in GitHub Issue #8 (including the `SAVIGS` spelling) while working seamlessly in Python.
- **Alternatives considered**:
  - Requiring a Python-only env var name: Rejected because Issue #8 explicitly defines `SPRING_DATASOURCE_SAVIGS_URL`.

### 3. Lazy Schema Initialization & Per-Request Error Handling (`FR-011`)
- **Decision**: Do not connect to PostgreSQL at module import time. Instead, validate env vars and run idempotent `CREATE TABLE IF NOT EXISTS` + `INSERT ... ON CONFLICT (name) DO NOTHING` on first request (guarded by a module-level flag/lock), returning HTTP `503 Service Unavailable` with JSON error details if config is missing or PostgreSQL is unreachable.
- **Rationale**: Aligns with Constitution Principle III (Robust Error Resilience & Fallbacks) and user clarification (`Q3 -> B`), ensuring `app.py` auto-discovery never crashes the rest of the Phone Dashboard when PostgreSQL is unconfigured or offline.
- **Alternatives considered**:
  - Connecting at import time (like `telegram_bot.py`): Rejected because it would crash the entire dashboard on startup.

### 4. Atomic Batch `POST` Validation & Rollback
- **Decision**: Validate the entire incoming JSON list (non-empty list check, required fields, `YYYY-MM` regex + month `01`–`12`, integer type/64-bit bounds for `financialStatus`, lookup resolution, and in-batch duplicate `(yearMonth, typeOfFund, assetClassType)` detection) before executing inserts inside a single database transaction.
- **Rationale**: Satisfies `FR-001` all-or-nothing semantics (`Q4 -> A`, `Q5 -> A`) and avoids partial writes on validation or uniqueness failures.
- **Alternatives considered**:
  - Row-by-row autocommit: Rejected because partial failures would leave half-saved batches.
