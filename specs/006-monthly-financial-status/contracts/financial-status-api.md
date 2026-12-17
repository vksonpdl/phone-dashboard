# API Contract: Monthly Financial Status Tracker

**Base Path**: `/api/v1/financial-status`  
**Content-Type**: `application/json`

## Endpoints

### 1. Batch Create Financial Status Records (`POST /api/v1/financial-status`)
Creates one or more monthly snapshots atomically (all-or-nothing).

- **Request Body**: Non-empty JSON array of objects:
  ```json
  [
    {
      "yearMonth": "2026-12",
      "typeOfFund": "Savings",
      "assetClassType": "HDFC",
      "financialStatus": 150000
    },
    {
      "yearMonth": "2026-12",
      "typeOfFund": "Debt",
      "assetClassType": "Credit Card",
      "financialStatus": -50000
    }
  ]
  ```
- **Responses**:
  - `201 Created`: `{"items": [ <created record objects> ]}`
  - `400 Bad Request`: Non-list payload, empty list, missing fields, invalid `yearMonth`, invalid `financialStatus`, or unknown `typeOfFund` / `assetClassType`.
  - `409 Conflict`: Duplicate `(yearMonth, typeOfFund, assetClassType)` in batch or existing database; entire batch rolled back.
  - `503 Service Unavailable`: Database configuration missing or PostgreSQL unreachable.

### 2. List / Filter Financial Status Records (`GET /api/v1/financial-status`)
- **Query Parameters** (all optional): `yearMonth`, `typeOfFund`, `assetClassType`
- **Responses**:
  - `200 OK`: `{"items": [ <record objects> ]}`
  - `400 Bad Request`: Invalid `yearMonth` filter format
  - `503 Service Unavailable`: Database unavailable

### 3. Get Single Financial Status Record (`GET /api/v1/financial-status/<int:record_id>`)
- **Responses**:
  - `200 OK`: `<record object>`
  - `404 Not Found`: Record does not exist
  - `503 Service Unavailable`: Database unavailable

### 4. Update Financial Status Record (`PUT /api/v1/financial-status/<int:record_id>`)
- **Request Body**: JSON object `{ "yearMonth", "typeOfFund", "assetClassType", "financialStatus" }`
- **Behavior**: Preserves `created_date_time`, refreshes `last_updated_time`, enforces validation and uniqueness.
- **Responses**:
  - `200 OK`: `<updated record object>`
  - `400 Bad Request`: Validation error
  - `404 Not Found`: Record does not exist
  - `409 Conflict`: Updated `(yearMonth, typeOfFund, assetClassType)` collides with another record
  - `503 Service Unavailable`: Database unavailable

### 5. Delete Financial Status Record (`DELETE /api/v1/financial-status/<int:record_id>`)
- **Responses**:
  - `200 OK`: `{"deleted": true, "id": <record_id>}`
  - `404 Not Found`: Record does not exist
  - `503 Service Unavailable`: Database unavailable

### 6. List Seeded Lookup Categories (`GET /api/v1/financial-status/lookups`)
- **Responses**:
  - `200 OK`: `{"typeOfFund": [...], "assetClassType": [...]}`
  - `503 Service Unavailable`: Database unavailable

## Standard Record Object Shape

```json
{
  "id": 1,
  "yearMonth": "2026-12",
  "typeOfFund": "Savings",
  "assetClassType": "HDFC",
  "financialStatus": 150000,
  "createdDateTime": "2026-12-17T10:30:00",
  "lastUpdatedTime": "2026-12-17T10:30:00"
}
```
