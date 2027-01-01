# Research: Budget Planner Tab

## Decisions

### 1. "Planner for" Period Selector Options
- **Decision**: Render a `<select id="bp-period-select">` labeled `Planner for:` dynamically populated on init with two `<option>` values: current local month (`YYYY-MM`, label e.g. `December 2026`) and upcoming month (`YYYY-MM` rolling across Dec->Jan cleanly, label e.g. `January 2027`).
- **Rationale**: Strictly constrains the selector to the two required options (current month & upcoming month) while staying accurate at any calendar date (including December -> January year rollover).

### 2. Encryption Scope & Pending Computation
- **Decision**: Store `planner_period VARCHAR(7) NOT NULL` in plaintext for indexed `WHERE planner_period = %s` filtering, and encrypt all 6 sensitive financial fields (`category`, `total_amount`, `paid_amount`, `pending_amount`, `payment_type`, `spend_type`) as `TEXT` using `encrypt_value` / `decrypt_value` from `modules/finance_crypto.py`. Compute `pending_amount = round(total_amount - paid_amount, 2)` authoritatively on the server.
- **Rationale**: Matches `modules/vehicle_loan.py` (where `payment_date` is queried/ordered in SQL while financial/descriptive fields are Fernet-encrypted).

### 3. Real-Time Summary Table Aggregation
- **Decision**: Compute Summary Table rows in JS (`computeBudgetSummaryRows(items)`) grouped by `paymentType`, summing `totalAmount`, `paidAmount`, and `pendingAmount` rounded to 2 decimals, and render both Summary and Detailed tables through `sortRows(...)` with `textContent` escaping.
- **Rationale**: Guarantees instant real-time updates on Add/Edit/Delete/Period switch with zero extra API round-trips.
