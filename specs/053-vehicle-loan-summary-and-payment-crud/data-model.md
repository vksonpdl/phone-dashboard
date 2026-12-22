# Data Model: Vehicle Loan Summary & Payment Row CRUD

- `vehicle_loan_details.interest_rate`: Updated from `NUMERIC(6, 2)` to `TEXT` so single values (`"8.75"`) or comma-separated rate histories (`"8.5, 8.75, 9.0"`) persist cleanly.
- `vehicle_loan_payments`: Unchanged schema; `PUT /api/v1/finance/vehicle-loan/payments/<id>` updates `payment_date`, encrypted `emi_amount`, encrypted `interest_payment`, encrypted `principal_payment`, `status`, encrypted `notes`, and `updated_at`.
