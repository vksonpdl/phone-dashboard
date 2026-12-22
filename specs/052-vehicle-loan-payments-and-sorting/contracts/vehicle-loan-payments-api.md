# Contract: Vehicle Loan Payments API (`/api/v1/finance/vehicle-loan/payments`)

**Access Tier**: Secured (`@finance_auth_required`: Flask-Login session + `X-CSRFToken` on mutations, or `Authorization: Bearer <FINANCE_API_TOKEN>`)

## `GET /api/v1/finance/vehicle-loan/payments`
Returns `200 OK` JSON `{"items": [...]}` ordered by `payment_date ASC, id ASC`, decrypting `emiAmount`, `interestPayment`, `principalPayment`, and `notes`. Raises HTTP `500` JSON on `DecryptionError`.

## `POST /api/v1/finance/vehicle-loan/payments`
Validates `paymentDate` (`YYYY-MM-DD`), `emiAmount > 0`, `interestPayment >= 0`, `principalPayment >= 0`, `status` in `("Completed", "Pending", "Inprogress")`, and optional `notes`; encrypts sensitive fields; inserts row; returns `201 Created` JSON with decrypted entry.
