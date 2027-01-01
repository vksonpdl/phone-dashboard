# Data Model: Budget Planner Enhancements

## Updated Table: `budget_planner_items`
- Added column: `is_default TEXT` (Fernet-encrypted `"true"` / `"false"`; `NULL`/empty legacy rows deserialize as `False`).
- Updated enum constraint in validation: `payment_type` in `("Credit Card", "Online Transaction")` (`"Cash"` removed).
