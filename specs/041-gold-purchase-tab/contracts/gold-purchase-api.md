# Contract: `/api/v1/gold-purchase/*` (Secured)

All endpoints require `@finance_auth_required` (Browser Session + `X-CSRFToken` on mutations, or `Authorization: Bearer <FINANCE_API_TOKEN>`). Unauthenticated requests return `401` JSON `{"error": "Authentication required"}`.

## Endpoints
- `GET /api/v1/gold-purchase/scheme` → `200` `{ schemeId, storeLocation, schemeCode, startDate, updatedAt }`
- `PUT /api/v1/gold-purchase/scheme` → `200` (upserts `schemeId`, `storeLocation`, `schemeCode`, `startDate`; `400` on invalid/missing fields)
- `GET /api/v1/gold-purchase/entries` → `200` `{ items: [...], totals: { count, totalAmount, totalWeightGrams } }`
- `POST /api/v1/gold-purchase/entries` → `201` (creates entry; auto-computes `weightGrams = round(purchaseAmount / goldRate, 4)` if omitted; `400` on invalid fields)
- `PUT /api/v1/gold-purchase/entries/<int:entry_id>` → `200` (updates entry; `404` if missing)
- `DELETE /api/v1/gold-purchase/entries/<int:entry_id>` → `200` (deletes entry; `404` if missing)
