# Data Model: Gold Purchase Tab in Finance Status Tracker

## 1. `gold_scheme_summary` (PostgreSQL)
- `id`: `INTEGER PRIMARY KEY CHECK (id = 1)`
- `scheme_id`: `VARCHAR(100) NOT NULL DEFAULT ''`
- `store_location`: `VARCHAR(200) NOT NULL DEFAULT ''`
- `scheme_code`: `VARCHAR(100) NOT NULL DEFAULT ''`
- `start_date`: `DATE` (nullable)
- `updated_at`: `TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP`

## 2. `gold_purchase_entries` (PostgreSQL)
- `id`: `BIGSERIAL PRIMARY KEY`
- `purchase_date`: `DATE NOT NULL`
- `purchase_amount`: `NUMERIC(12, 2) NOT NULL CHECK (purchase_amount > 0)`
- `purchase_mode`: `VARCHAR(30) NOT NULL CHECK (purchase_mode IN ('CASH', 'CREDIT CARD', 'UPI-PhonePe', 'UPI-Google Pay'))`
- `gold_rate`: `NUMERIC(12, 2) NOT NULL CHECK (gold_rate > 0)`
- `weight_grams`: `NUMERIC(12, 4) NOT NULL CHECK (weight_grams > 0)`
- `payment_status`: `VARCHAR(20) NOT NULL CHECK (payment_status IN ('Confirmed', 'Pending', 'In-Progress'))`
- `created_at`: `TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP`
- `updated_at`: `TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP`
