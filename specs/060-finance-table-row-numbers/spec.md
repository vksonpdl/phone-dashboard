# Feature Specification: Sequential Row Numbering & Detailed Plan Header Rename

**Feature Branch**: `060-finance-table-row-numbers`  
**Created**: 2027-01-01  
**Status**: Draft  
**Input**: User description: "Apply the following UI enhancements to the Finance Status Tracker dashboard in the Patoli MotoHub Flask application: rename Detailed Plan Table to Detailed Plan, add sequential row-number column (#) as first column in Detailed Plan and Loan Payment History tables."

**Access Control Classification**: Login Required: Yes (resides inside the existing protected Finance Status Tracker UI; no new routes or API changes).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Budget Planner Detailed Plan Rename & Row Numbers (Priority: P1)

As a user viewing the **Budget Planner** tab, I want the **Detailed Plan Table** section header renamed to **Detailed Plan** and a sequential `#` row-number column (`1, 2, 3, ...`) as the first column (to the left of `Category`), so I can quickly count and reference budget items.

**Why this priority**: Improves readability and consistency with the Gold Purchase Details table.

**Independent Test**: Open the Budget Planner tab, verify the section heading reads `Detailed Plan`, verify `#` is the first column in `#bp-detail-table`, and verify rows are numbered `1, 2, 3, ...` dynamically on load, add, edit, delete, sort, or clone.

**Acceptance Scenarios**:

1. **Given** the Budget Planner tab is displayed, **When** inspecting the section heading and table header, **Then** the heading reads **Detailed Plan** and `#` is the first column to the left of `Category`.
2. **Given** budget items exist in `#bp-detail-body`, **When** rows are rendered or sorted, **Then** the first cell of each row displays `1, 2, 3, ...` in visible display order.

---

### User Story 2 - Vehicle Loan Payment History Sequential Row Numbers (Priority: P2)

As a user viewing the **Vehicle Loan** tab, I want a sequential `#` row-number column (`1, 2, 3, ...`) as the first column of the **Loan Payment History** table, numbering all visible rows across both database-persisted payment records and dynamically generated future EMI rows, so I can see the installment sequence at a glance.

**Why this priority**: Makes it easy to track total installment count and position across persisted and projected rows.

**Independent Test**: Open the Vehicle Loan tab, verify `#` is the first column in `#vehicle-loan-payments-table`, and verify rows number `1, 2, 3, ...` across persisted and projected rows, updating automatically on sort, insert, edit, or delete.

**Acceptance Scenarios**:

1. **Given** the Loan Payment History table renders persisted and/or projected rows, **When** displayed or sorted, **Then** the first column (`#`) numbers every visible row sequentially (`1, 2, 3, ...`).

---

### Edge Cases

- What happens when either table has 0 rows? The empty-state `<td colSpan="...">` spans all columns including `#` (`colSpan = 9` for Detailed Plan, `colSpan = 8` for Loan Payment History).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: In `static/finance-status.html`, rename the Budget Planner heading `Detailed Plan Table` to `Detailed Plan` and add `<th>#</th>` as the first column of `#bp-detail-table` (to the left of `Category`).
- **FR-002**: In `static/finance-status.html`, add `<th>#</th>` as the first column of `#vehicle-loan-payments-table` (to the left of `Payment Date`).
- **FR-003**: In `static/finance-status.js`, update `renderBudgetDetails()` and `renderVehicleLoanPayments()` to render sequential 1-based row numbers (`idx + 1`) as the first `<td>` of every rendered row and update empty-state `colSpan` (`9` and `8` respectively).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Budget Planner displays heading `Detailed Plan` and sequential `#` (`1, 2, 3, ...`) in the first column of `#bp-detail-table`.
- **SC-002**: Vehicle Loan Payment History displays sequential `#` (`1, 2, 3, ...`) across all visible persisted and projected rows, updating automatically on sort, insert, edit, or delete.
