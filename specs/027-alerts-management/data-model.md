# Data Model: Alerts Management

## PostgreSQL Table: `alerts`

```sql
CREATE TABLE IF NOT EXISTS alerts (
    id BIGSERIAL PRIMARY KEY,
    alert_type VARCHAR(10) NOT NULL CHECK (alert_type IN ('INFO', 'WARN', 'ERROR')),
    alert_message TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts (created_at DESC);
```

## Columns & Validation Rules

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `BIGSERIAL` | `PRIMARY KEY` | Auto-incrementing unique alert identifier. |
| `alert_type` | `VARCHAR(10)` | `NOT NULL`, `IN ('INFO', 'WARN', 'ERROR')` | Normalized uppercase severity level. |
| `alert_message` | `TEXT` | `NOT NULL`, non-empty after trim check | Full alert text preserving newlines and indentation. |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | UTC-aware creation timestamp (serialized ISO-8601). |
