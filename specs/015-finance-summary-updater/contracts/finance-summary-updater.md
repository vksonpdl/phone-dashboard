# UI & API Contract: Finance Summary Updater Tab

- **Tab Label**: `Finance Summary Updater`
- **APIs Consumed**:
  - `GET /api/v1/financial-status` (to populate distinct `yearMonth` dropdown options)
  - `GET /api/v1/financial-status?yearMonth=<period>` (to load **Records Table**)
  - `GET /api/v1/financial-status/lookups` (to populate `typeOfFund` & `assetClassType` dropdowns)
  - `POST /api/v1/financial-status` (single-item array `[{ yearMonth, typeOfFund, assetClassType, financialStatus }]`; handles `201`, `400`, `409` duplicate error, `503`)
  - `PUT /api/v1/financial-status/<id>` (updates `financialStatus` & `last_updated_time`; handles `200`, `400`, `404`, `503`)
  - `DELETE /api/v1/financial-status/<id>` (deletes record; handles `200`, `404`, `503`)
