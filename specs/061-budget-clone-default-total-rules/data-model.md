# Data Model: Clone Budget Field Mapping

- `isDefault == True`: `totalAmount = source.totalAmount`, `paidAmount = 0.0`, `pendingAmount = source.totalAmount`
- `isDefault == False`: `totalAmount = 0.0`, `paidAmount = 0.0`, `pendingAmount = 0.0`
- Preserved: `category`, `isDefault`, `paymentType`, `spendType` (all encrypted at rest).
