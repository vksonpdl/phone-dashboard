# Contract: Vehicle Loan API (`/api/v1/finance/vehicle-loan`)

**Access Tier**: Secured (`@finance_auth_required`: Flask-Login session + `X-CSRFToken` on mutations, or `Authorization: Bearer <FINANCE_API_TOKEN>`)

## `GET /api/v1/finance/vehicle-loan`
Returns `200 OK` JSON with all 10 loan fields (empty/null defaults if not yet created). Raises HTTP `500` JSON on decryption failure.

## `PUT` / `POST /api/v1/finance/vehicle-loan`
Validates all 10 fields, encrypts `borrower_name`, `loan_account_no`, `branch_ifsc`, `sanction_amount`, and `monthly_emi` with Fernet, upserts `id = 1`, and returns `200 OK` JSON with decrypted fields.

## `DELETE /api/v1/finance/vehicle-loan`
Not exposed (returns `405 Method Not Allowed`).
