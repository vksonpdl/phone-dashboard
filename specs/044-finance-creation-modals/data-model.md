# Data Model: Config Mapping & Summary Updater Creation Modals

No backend data model or PostgreSQL schema changes are introduced. Existing API payloads remain unchanged:

- **Summary Updater (`POST /api/v1/financial-status`)**:
  `[{ "yearMonth": "YYYY-MM", "typeOfFund": "<string>", "assetClassType": "<string>", "financialStatus": <integer> }]`
- **Config Mapping (`POST /api/v1/financial-status/mappings`)**:
  `{ "assetClassType": "<string>", "typeOfFunds": ["<string>", ...] }`
