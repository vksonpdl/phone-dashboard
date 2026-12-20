# Data Model: Gold Purchase Modal & Auto-Calculated Weight

## Entity: Gold Purchase Entry (`gold_purchase_entries`)

No PostgreSQL schema changes are required. The existing `gold_purchase_entries` table already stores `weight_grams NUMERIC(12, 4) NOT NULL CHECK (weight_grams > 0)`.

| Field (DB Column) | JSON Key | Type | Constraints & Calculation |
| --- | --- | --- | --- |
| `id` | `id` | `SERIAL PRIMARY KEY` | Auto-generated |
| `purchase_date` | `purchaseDate` | `DATE NOT NULL` | Valid `YYYY-MM-DD` date |
| `purchase_amount` | `purchaseAmount` | `NUMERIC(12, 2) NOT NULL` | Required, numeric, strictly `> 0` (rounded to 2 decimals) |
| `purchase_mode` | `purchaseMode` | `TEXT NOT NULL` | One of `CASH`, `CREDIT CARD`, `UPI-PhonePe`, `UPI-Google Pay` |
| `gold_rate` | `goldRate` | `NUMERIC(12, 2) NOT NULL` | Required, numeric, strictly `> 0` (rounded to 2 decimals) |
| `weight_grams` | `weightGrams` | `NUMERIC(12, 4) NOT NULL` | **Server-computed only**: `round(purchase_amount / gold_rate, 4)` |
| `payment_status` | `paymentStatus` | `TEXT NOT NULL` | One of `Confirmed`, `Pending`, `In-Progress` |
| `created_at` | `createdAt` | `TIMESTAMPTZ` | Auto-managed |
| `updated_at` | `updatedAt` | `TIMESTAMPTZ` | Auto-managed |

## Validation Rules

1. `purchaseAmount` must be present, numeric, finite, and `> 0`; otherwise reject with HTTP 400 JSON.
2. `goldRate` must be present, numeric, finite, and `> 0`; otherwise reject with HTTP 400 JSON.
3. Any client-supplied `weightGrams` value is ignored; `weight_grams` is always derived server-side as `round(purchase_amount / gold_rate, 4)`.
4. Summary totals (`totals.totalWeightGrams`) continue summing `weightGrams` across all persisted entries rounded to 4 decimal places.
