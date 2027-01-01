# API Contract: Budget Planner (`/api/v1/finance/budget-planner`)

All endpoints enforce `@finance_auth_required` (Flask-Login session + `X-CSRFToken` on mutations, or `Authorization: Bearer <FINANCE_API_TOKEN>`).

## Endpoints

### `GET /api/v1/finance/budget-planner?period=YYYY-MM`
- **Query Param**: `period` (optional; defaults to current `YYYY-MM` if omitted; must match `^\d{4}-(0[1-9]|1[0-2])$`).
- **Response `200`**: `{ "period": "2026-12", "items": [ { "id", "plannerPeriod", "category", "totalAmount", "paidAmount", "pendingAmount", "paymentType", "spendType", "createdAt", "updatedAt" } ] }`
- **Errors**: `400` invalid `period`, `401` unauthenticated, `500` decryption failure.

### `POST /api/v1/finance/budget-planner`
- **Body**: `{ "plannerPeriod": "YYYY-MM", "category": "...", "totalAmount": 1000, "paidAmount": 400, "paymentType": "Cash|Credit Card|Online Transaction", "spendType": "Investment|Expense" }`
- **Response `201`**: Serialized created item (with server-computed `pendingAmount = 600.0`).
- **Errors**: `400` validation error / missing CSRF, `401` unauthenticated.

### `PUT /api/v1/finance/budget-planner/<int:item_id>`
- **Body**: Same as `POST`.
- **Response `200`**: Serialized updated item.
- **Errors**: `400` validation error, `401` unauthenticated, `404` item not found.

### `DELETE /api/v1/finance/budget-planner/<int:item_id>`
- **Response `200`**: `{ "deleted": true, "id": <item_id> }`
- **Errors**: `401` unauthenticated, `404` item not found.
