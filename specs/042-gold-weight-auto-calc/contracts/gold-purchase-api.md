# Contract: Gold Purchase Entries API (`/api/v1/finance/gold-purchase/entries`)

**Access Tier**: Secured (`@finance_auth_required`: Flask-Login session + `X-CSRFToken` on mutations, or `Authorization: Bearer <FINANCE_API_TOKEN>`)

## `POST /api/v1/finance/gold-purchase/entries`

Create a new gold purchase entry. `weightGrams` is computed authoritatively on the server and does not need to be sent by the client (any sent `weightGrams` is ignored).

### Request JSON

```json
{
  "purchaseDate": "2026-12-20",
  "purchaseAmount": 15000,
  "purchaseMode": "UPI-PhonePe",
  "goldRate": 7500,
  "paymentStatus": "Confirmed"
}
```

### Success Response (`201 Created`)

```json
{
  "id": 1,
  "purchaseDate": "2026-12-20",
  "purchaseAmount": 15000.0,
  "purchaseMode": "UPI-PhonePe",
  "goldRate": 7500.0,
  "weightGrams": 2.0,
  "paymentStatus": "Confirmed",
  "createdAt": "2026-12-20T07:50:00+05:30",
  "updatedAt": "2026-12-20T07:50:00+05:30"
}
```

### Validation Error Responses (`400 Bad Request`)

- Missing, non-numeric, zero, or negative `purchaseAmount`:
  `{"error": "purchaseAmount must be a positive number."}` (or `"purchaseAmount is required."`)
- Missing, non-numeric, zero, or negative `goldRate`:
  `{"error": "goldRate must be a positive number."}` (or `"goldRate is required."`)

## `PUT /api/v1/finance/gold-purchase/entries/<int:entry_id>`

Update an existing gold purchase entry. Accepts the same payload fields and authoritatively recalculates `weightGrams = round(purchaseAmount / goldRate, 4)` on the server, returning `200 OK` with the updated entry JSON (or `400` on invalid input, `404` if not found).
