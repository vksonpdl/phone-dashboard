# Interface Contracts: Fund-to-Asset Mapping & Config Tab

## 1. `POST /api/v1/financial-status` (Enhanced Validation)
- Validates each item's `(typeOfFund, assetClassType)` exists in `fund_asset_mapping` AND `asset_class_type.is_active = TRUE`.
- Returns `400 Bad Request` with a clear error message if the mapping is invalid or the `assetClassType` is inactive.

## 2. `GET /api/v1/financial-status/mappings`
- Query param: `includeInactive=true|false` (default `false`).
- Returns `200 OK`:
  ```json
  {
    "mappings": [
      {
        "id": 1,
        "typeOfFund": "Savings",
        "assetClassType": "Kunhimangalam Service Bank",
        "assetClassId": 1,
        "isActive": true
      }
    ]
  }
  ```

## 3. `POST /api/v1/financial-status/mappings`
- Request: `{ "assetClassType": "New Asset", "typeOfFunds": ["Savings", "Investment"] }`
- Validates non-empty `assetClassType` and non-empty `typeOfFunds` list of valid `type_of_fund` names.
- Inserts `asset_class_type` (`409 Conflict` if name already exists) and all `fund_asset_mapping` rows atomically, returning `201 Created` with created mappings.

## 4. `PATCH /api/v1/financial-status/asset-classes/<int:asset_id>/status`
- Request: `{ "isActive": false }` (or `true`).
- Updates `asset_class_type.is_active` and returns `200 OK` (`{ "id": asset_id, "name": ..., "isActive": ... }`), or `404 Not Found`.

## 5. SPA UI (`/finance-status`)
- **Tabs**: `Summary` (renamed from `Index / Summary`), `Finance Summary Updater`, `Config Mapping`.
- **Finance Summary Updater**:
  - **Allowed Type of Fund - Asset Class / Type mapping** section directly above **Add New Record**.
  - **Add New Record** dynamically filters `Type of Fund` and `Asset Class / Type` to active mapped pairs not yet present in the selected Period, and disables with a message when all allowed combinations exist.
- **Config Mapping**:
  - Displays all mappings (active & inactive).
  - Add new `Asset Class / Type` with one-to-many `Type of Fund` checkboxes.
  - Soft delete (`isActive: false`) / Re-activate (`isActive: true`) buttons per `Asset Class / Type`.
