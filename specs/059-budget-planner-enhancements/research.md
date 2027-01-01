# Research: Budget Planner Enhancements

## Decisions

### 1. Backward-Compatible `is_default` Encryption
- **Decision**: Add `is_default TEXT` via `ALTER TABLE budget_planner_items ADD COLUMN IF NOT EXISTS is_default TEXT` in `_ensure_schema(conn)`. Store `encrypt_value("true")` / `encrypt_value("false")` on `POST`/`PUT`/`clone`. On read (`_serialize_item`), if `row[8]` is `None` or `""`, return `False`; otherwise decrypt via `decrypt_value(row[8], str).lower() == "true"`.
- **Rationale**: Legacy rows created before `is_default` was added have `NULL` in that column; treating `NULL`/empty as `False` avoids `InvalidToken` errors without requiring a destructive migration, while any non-empty value still enforces strict Fernet decryption.

### 2. Clone Budget Conflict Handling
- **Decision**: `POST /api/v1/finance/budget-planner/clone` accepts `{ "sourcePeriod": "YYYY-MM" }`, computes `targetPeriod` (`source + 1 month`), decrypts existing target categories into a `set` of `cat.strip().lower()`, and inserts only source items not in that set with `paidAmount = 0.0`, `pendingAmount = totalAmount`.
- **Rationale**: Guarantees case-insensitive trimmed duplicate skipping and leaves all existing target records untouched.
