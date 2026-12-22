# Data Model: Vehicle Loan Details (`vehicle_loan_details`)

| DB Column | JSON Key | DB Type | Encrypted at Rest | Notes |
| --- | --- | --- | --- | --- |
| `id` | — | `INTEGER PRIMARY KEY CHECK (id = 1)` | No | Singleton row |
| `borrower_name` | `borrowerName` | `TEXT NOT NULL DEFAULT ''` | Yes (`str`) | Required on save |
| `loan_account_no` | `loanAccountNo` | `TEXT NOT NULL DEFAULT ''` | Yes (`str`) | Required on save |
| `vehicle_details` | `vehicleDetails` | `TEXT NOT NULL DEFAULT ''` | No | Required on save |
| `branch_ifsc` | `branchIfsc` | `TEXT NOT NULL DEFAULT ''` | Yes (`str`) | Required on save |
| `sanction_date` | `sanctionDate` | `DATE` | No | `YYYY-MM-DD` |
| `sanction_amount` | `sanctionAmount` | `TEXT` | Yes (`float`) | Positive number |
| `interest_rate` | `interestRate` | `NUMERIC(6, 2)` | No | Positive percentage (p.a.) |
| `loan_tenure` | `loanTenure` | `TEXT NOT NULL DEFAULT ''` | No | e.g., `"60 Months"` |
| `monthly_emi` | `monthlyEmi` | `TEXT` | Yes (`float`) | Positive number |
| `first_installment_date` | `firstInstallmentDate` | `DATE` | No | `YYYY-MM-DD` |
| `updated_at` | `updatedAt` | `TIMESTAMPTZ` | No | Auto-managed |
