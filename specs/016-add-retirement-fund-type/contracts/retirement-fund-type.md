# Interface Contracts: Add Retirement Fund Type

## 1. `GET /api/v1/financial-status/lookups`

- **Response (`200 OK`)**:
  - `typeOfFund` array includes `"Retirement Fund"` alongside `"Savings"`, `"Emergency Fund"`, `"Kuri"`, `"Investment"`, and `"Debt"`.

## 2. `POST /api/v1/financial-status` & `PUT /api/v1/financial-status/<id>`

- **Request**: Accepts `typeOfFund: "Retirement Fund"` with any valid `yearMonth`, `assetClassType`, and signed integer `financialStatus`.
- **Response**: `201 Created` (POST) / `200 OK` (PUT) returning serialized record(s) with `"typeOfFund": "Retirement Fund"`.

## 3. Finance Status Tracker UI (`/finance-status`)

- **Finance Summary Updater**: `#updater-add-fund` dropdown includes `Retirement Fund`; `#updater-records-body` renders `Retirement Fund` rows with inline Edit and Delete.
- **Index / Summary**:
  - Summary cards include `Retirement Fund` balances in **Gross Assets** and **Net Worth**.
  - `FUND_COLORS["Retirement Fund"]` provides a dedicated SVG chart color (`#06b6d4`) in both **Fund-Type Allocation** and **Fund-Type Progress Over Time**.
  - **Fund-Type Progress** and **Asset Class Breakdown** tables display and sort `Retirement Fund` rows normally.
