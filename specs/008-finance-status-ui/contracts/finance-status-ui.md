# UI & Route Contract: `/finance-status` SPA

## Routes

- `GET /finance-status`: Serves `static/finance-status.html` (`200 OK`, `text/html`).

## Backend APIs Consumed

1. `GET /api/v1/financial-status` — Populates **Index / Summary** tab metrics, fund-type subtotals, and month-over-month progress.
2. `GET /api/v1/financial-status/lookups` — Populates `typeOfFund` and `assetClassType` `<select>` dropdowns in **Add Finance Summary** tab.
3. `POST /api/v1/financial-status` — Submits the batch array from **Add Finance Summary** and displays the HTTP/JSON response status (`201`, `400`, `409`, `503`).
