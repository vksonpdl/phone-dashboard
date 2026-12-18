# Contract: Alerts REST API (`/api/alerts`)

All endpoints require authentication via either an active Google OAuth web session or a valid `X-API-Key` request header (when auth is configured).

## `GET /api/alerts`
- **Query Parameters**:
  - `page` (int, default `1`, min `1`)
  - `page_size` / `limit` (int, default `10`, allowed `1..100`)
  - `sort_by` (`created_at` | `alert_type` | `alert_message`, default `created_at`)
  - `sort_order` (`asc` | `desc`, default `desc`)
- **200 OK**:
```json
{
  "alerts": [
    {
      "id": 12,
      "alert_type": "ERROR",
      "alert_message": "Disk usage exceeded 90%\nPath: /data",
      "created_at": "2026-12-18T11:40:00+00:00"
    }
  ],
  "total_count": 42,
  "page": 1,
  "page_size": 10,
  "total_pages": 5
}
```
- **400 Bad Request**: Invalid `page`, `page_size`/`limit`, `sort_by`, or `sort_order`.

## `POST /api/alerts`
- **Request JSON**:
```json
{
  "alert_type": "WARN",
  "alert_message": "High memory usage detected"
}
```
- **Validation**:
  - `alert_type` must be `INFO`, `WARN`, or `ERROR` (case-insensitive input normalized to uppercase, or exact valid enum).
  - `alert_message` must be a non-empty string (preserves newlines).
- **201 Created**: Returns `{"alert": { ... }}`.
- **400 Bad Request**: Missing/invalid `alert_type` or empty `alert_message`.

## `DELETE /api/alerts/<id>`
- **200 OK**: `{"deleted_id": 12}`
- **404 Not Found**: `{"error": "Alert with id 12 not found"}`

## `DELETE /api/alerts`
- **200 OK**: `{"deleted_count": 42}`
