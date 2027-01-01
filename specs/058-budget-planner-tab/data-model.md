# Data Model: Budget Planner

## Database Table: `budget_planner_items`

| Column | Type | Constraints | Encryption |
|--------|------|-------------|------------|
| `id` | `BIGSERIAL` | `PRIMARY KEY` | Plaintext |
| `planner_period` | `VARCHAR(7)` | `NOT NULL` (`YYYY-MM`) | Plaintext (query key) |
| `category` | `TEXT` | `NOT NULL` | Fernet (`str`) |
| `total_amount` | `TEXT` | `NOT NULL` | Fernet (`float`, `>= 0`) |
| `paid_amount` | `TEXT` | `NOT NULL` | Fernet (`float`, `>= 0`) |
| `pending_amount` | `TEXT` | `NOT NULL` (`round(total - paid, 2)`) | Fernet (`float`) |
| `payment_type` | `TEXT` | `NOT NULL` (`Cash` \| `Credit Card` \| `Online Transaction`) | Fernet (`str`) |
| `spend_type` | `TEXT` | `NOT NULL` (`Investment` \| `Expense`) | Fernet (`str`) |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Plaintext |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Plaintext |
