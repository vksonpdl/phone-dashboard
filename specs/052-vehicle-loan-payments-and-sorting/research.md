# Phase 0 Research: Loan Payment History & Universal Table Sorting

## Decisions

### 1. Reusing `sortRows` & `updateSortIndicators` Across All Tables
- **Decision**: Add `gold`, `updater`, and `loanPayments: { col: "paymentDate", dir: "asc" }` entries to `state.sort` in `static/finance-status.js`, enhance `sortRows(rows, sortCfg)` to coerce numeric strings cleanly when needed while preserving `YYYY-MM-DD` chronological and case-insensitive `localeCompare` sorting, and add `th.sortable` + `<span class="sort-ind"></span>` headers to **Loan Payment History**, **Gold Purchase Details**, and **Records for Selected Period**.
- **Rationale**: Reuses the exact existing sorting engine from Summary tables with zero duplicated sorting logic.

### 2. Encrypted `vehicle_loan_payments` Storage
- **Decision**: Store `emi_amount`, `interest_payment`, `principal_payment`, and `notes` as encrypted `TEXT` via `encrypt_value` / `decrypt_value` in `modules/vehicle_loan.py`, with `payment_date DATE NOT NULL` and `status VARCHAR(20) CHECK (status IN ('Completed', 'Pending', 'Inprogress'))`.
- **Rationale**: Consistent with `vehicle_loan_details` and `gold_purchase_entries` Fernet encryption at rest.
