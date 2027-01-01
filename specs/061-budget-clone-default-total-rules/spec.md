# Feature Specification: Budget Planner Clone Budget Default-Based Total Rules

**Feature Branch**: `061-budget-clone-default-total-rules`  
**Created**: 2027-01-01  
**Status**: Draft  
**Input**: User description: "Refine the Clone Budget button behavior on the Budget Planner tab of the Finance Status Tracker dashboard in the Patoli MotoHub Flask application to enforce Default-based Total copying and Paid/Pending reset rules."

**Access Control Classification**: Login Required: Yes (updates existing secured `POST /api/v1/finance/budget-planner/clone` endpoint enforcing `@finance_auth_required`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Clone Default Items With Total & Non-Default Items With Zero Total (Priority: P1)

As an authenticated user cloning my monthly budget into the next month, I want items marked **Default** (`true`) to retain their planned `Total` amount (with `Paid = 0` and `Pending = Total`) while non-default items (`isDefault = false`) copy their category/metadata with `Total = 0`, `Paid = 0`, and `Pending = 0`, so fixed recurring bills keep their amounts and variable categories start at `0` ready for next month's budgeting.

**Why this priority**: Directly enforces the requested Clone Budget financial logic for Default vs. non-Default items.

**Independent Test**: Create one `Default = true` item (`Total = 25000`, `Paid = 10000`) and one `Default = false` item (`Total = 15000`, `Paid = 15000`) in `2026-12`, call `POST /api/v1/finance/budget-planner/clone`, and verify `2027-01` receives the Default item with `Total = 25000, Paid = 0, Pending = 25000` and the non-Default item with `Total = 0, Paid = 0, Pending = 0`, while skipping any pre-existing target categories.

**Acceptance Scenarios**:

1. **Given** a source item with `isDefault == true` and `totalAmount == 25000`, **When** cloned into the next month, **Then** the cloned row has `totalAmount = 25000`, `paidAmount = 0`, `pendingAmount = 25000`, and preserves `category`, `isDefault`, `paymentType`, and `spendType`.
2. **Given** a source item with `isDefault == false` and `totalAmount == 15000`, **When** cloned into the next month, **Then** the cloned row has `totalAmount = 0`, `paidAmount = 0`, `pendingAmount = 0`, and preserves `category`, `isDefault`, `paymentType`, and `spendType`.
3. **Given** a category already exists in the target next month (case-insensitive trimmed match), **When** Clone Budget runs, **Then** that category is skipped and the existing target record remains untouched.

---

### Edge Cases

- What happens when the Clone Budget confirmation popup message is shown in the UI? The confirmation message clearly states that Default items keep their Total while non-Default items start with `Total = ₹0.00` and all cloned items reset `Paid` to `₹0.00`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: In `POST /api/v1/finance/budget-planner/clone`, for each cloned row (not already present in `targetPeriod`), `total_amt` MUST be `round(float(item["totalAmount"]), 2)` if `item["isDefault"]` is `True`, and `0.0` if `item["isDefault"]` is `False`.
- **FR-002**: In `POST /api/v1/finance/budget-planner/clone`, `paid_amount` MUST always be `0.0` and `pending_amount` MUST be `total_amt` (`Total - Paid`), with all sensitive fields Fernet-encrypted before database insertion.
- **FR-003**: `category`, `isDefault`, `paymentType`, and `spendType` MUST be preserved from the source item, and pre-existing categories in `targetPeriod` (case-insensitive trimmed) MUST remain untouched.
- **FR-004**: `docs/api.md` MUST reflect the updated Clone Budget behavior (`Default` keeps `Total`, non-default resets `Total` to `0`, `Paid = 0`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Cloned `Default = true` rows retain `Total` with `Paid = 0` and `Pending = Total`.
- **SC-002**: Cloned `Default = false` rows receive `Total = 0`, `Paid = 0`, and `Pending = 0`.
- **SC-003**: Duplicate categories in `targetPeriod` are skipped without modifying existing target rows.
