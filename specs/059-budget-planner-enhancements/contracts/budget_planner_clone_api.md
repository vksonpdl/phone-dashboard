# API Contract: Budget Planner Clone (`/api/v1/finance/budget-planner/clone`)

## `POST /api/v1/finance/budget-planner/clone`
- **Auth**: `@finance_auth_required`
- **Body**: `{ "sourcePeriod": "YYYY-MM" }`
- **Behavior**: Computes `targetPeriod` (`YYYY-MM + 1 month`), skips source items whose `category.strip().lower()` already exists in `targetPeriod`, inserts missing items into `targetPeriod` with `paidAmount = 0.0`, `pendingAmount = totalAmount`, and Fernet-encrypted fields.
- **Response `200`**: `{ "sourcePeriod": "2027-01", "targetPeriod": "2027-02", "clonedCount": 3, "skippedCount": 1 }`
- **Errors**: `400` invalid `sourcePeriod`, `401` unauthenticated.
