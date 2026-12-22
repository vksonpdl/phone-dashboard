# Contract: Vehicle Loan Payment Row Endpoints

**Access Tier**: Secured (`@finance_auth_required`: Flask-Login session + `X-CSRFToken` on mutations, or `Authorization: Bearer <FINANCE_API_TOKEN>`)

## `PUT /api/v1/finance/vehicle-loan/payments/<int:payment_id>`
Validates payload, encrypts `emiAmount`, `interestPayment`, `principalPayment`, and `notes` with Fernet, updates row by `id`, returns `200 OK` JSON (or `404` if not found, `400` on validation error, `500` on `DecryptionError`).

## `DELETE /api/v1/finance/vehicle-loan/payments/<int:payment_id>`
Deletes payment row by `id`, returning `200 OK` JSON `{"deleted": true, "id": payment_id}` (or `404` if not found).
