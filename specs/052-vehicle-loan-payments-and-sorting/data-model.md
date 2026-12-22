# Data Model: `vehicle_loan_payments`

| DB Column | JSON Key | DB Type | Encrypted at Rest | Notes |
| --- | --- | --- | --- | --- |
| `id` | `id` | `BIGSERIAL PRIMARY KEY` | No | Auto-generated |
| `payment_date` | `paymentDate` | `DATE NOT NULL` | No | `YYYY-MM-DD` |
| `emi_amount` | `emiAmount` | `TEXT NOT NULL` | Yes (`float`) | Positive number |
| `interest_payment` | `interestPayment` | `TEXT NOT NULL` | Yes (`float`) | Non-negative number (`>= 0`) |
| `principal_payment` | `principalPayment` | `TEXT NOT NULL` | Yes (`float`) | Non-negative number (`>= 0`) |
| `status` | `status` | `VARCHAR(20) NOT NULL` | No | `Completed`, `Pending`, or `Inprogress` |
| `notes` | `notes` | `TEXT NOT NULL DEFAULT ''` | Yes (`str`) | Optional string |
| `created_at` | `createdAt` | `TIMESTAMPTZ` | No | Auto-managed |
| `updated_at` | `updatedAt` | `TIMESTAMPTZ` | No | Auto-managed |
