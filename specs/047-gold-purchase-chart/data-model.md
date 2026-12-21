# Data Model: Gold Purchase Dual-Axis Chart

Derived client-side from `state.gold.entries` (fetched from `GET /api/v1/gold-purchase/entries`):

- **Chart Bucket (`GoldChartPoint`)**:
  - `date` (`string`, `YYYY-MM-DD`, sorted ascending)
  - `purchaseAmount` (`number`, sum of `purchaseAmount` for that date)
  - `weightGrams` (`number`, sum of `weightGrams` for that date)
  - `goldRate` (`number`, `purchaseAmount / weightGrams` weighted average rate in `₹/g`)
  - `count` (`number`, count of entries on that date)
