# Feature Specification: Sort All Columns in Finance Tables

**Feature Branch**: `013-finance-table-all-sorting`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "Enhancement for Finance Status Tracker dashboard: add the sorting logic for all the columns in Fund-Type Progress and Asset Class Breakdown"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sortable Text & Numeric Columns in Both Tables (Priority: P1)

A user reviewing **Fund-Type Progress** or **Asset Class Breakdown** on `/finance-status` wants to click **any** column header—including text columns (`Type of Fund`, `Asset Class / Type`) as well as numeric columns (`Current Status`, `Previous Month`, `Monthly Progress (Δ)`)—to sort rows in ascending or descending order while keeping the **Total** row pinned at the bottom.

**Why this priority**: Currently only numeric columns are sortable; sorting by `Type of Fund` or `Asset Class / Type` lets users group or locate specific accounts and categories alphabetically.

**Independent Test**: Can be tested by clicking every column header in **Fund-Type Progress** (`Type of Fund`, `Current Status`, `Previous Month`, `Monthly Progress (Δ)`) and **Asset Class Breakdown** (`Type of Fund`, `Asset Class / Type`, `Current Status`, `Previous Month`, `Monthly Progress (Δ)`), verifying rows toggle between ascending and descending order with a sort indicator while **Total** stays pinned at the bottom.

**Acceptance Scenarios**:

1. **Given** a user clicks a text column header (`Type of Fund` or `Asset Class / Type`) in either table, **When** that column was not previously sorted, **Then** the rows sort alphabetically ascending (`A → Z`) and display a sort direction indicator (`▲`).
2. **Given** the user clicks the same text column header a second time, **When** it is already sorted ascending, **Then** the rows toggle to descending alphabetical order (`Z → A`, `▼`).
3. **Given** a user clicks any numeric column header (`Current Status`, `Previous Month`, `Monthly Progress (Δ)`), **When** that column is sorted, **Then** it continues to sort numerically (descending first, toggling to ascending), and both tables keep their **Total** row pinned at the bottom.

---

### Edge Cases

- What happens when two rows have identical `Type of Fund` values in **Asset Class Breakdown**? Sorting remains stable/deterministic (e.g., tie-breaking by `Asset Class / Type` or original order).
- What happens when sorting text columns with mixed casing? Alphabetical comparison is case-insensitive (`localeCompare`).
- What happens when switching the **Period** dropdown? Active sort state for each table is preserved and applied to the newly selected month.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every column header in **Fund-Type Progress** (`Type of Fund`, `Current Status`, `Previous Month`, `Monthly Progress (Δ)`) MUST be clickable to sort that table's rows.
- **FR-002**: Every column header in **Asset Class Breakdown** (`Type of Fund`, `Asset Class / Type`, `Current Status`, `Previous Month`, `Monthly Progress (Δ)`) MUST be clickable to sort that table's rows.
- **FR-003**: Text columns (`Type of Fund`, `Asset Class / Type`) MUST sort case-insensitively alphabetically (defaulting to ascending `A → Z` on first click, toggling to `Z → A` on subsequent clicks); numeric columns MUST sort numerically (defaulting to descending on first click, toggling to ascending).
- **FR-004**: Both tables MUST display a clear sort indicator on the active column header and MUST keep their **Total** row pinned at the bottom regardless of sort column or direction.

### Key Entities

- **Table Sort State**: Per-table sort configuration (`col`: any column key, `dir`: `"asc"` | `"desc"`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of column headers across **Fund-Type Progress** (4 columns) and **Asset Class Breakdown** (5 columns) support bidirectional sorting with accurate ordering and pinned **Total** rows.
- **SC-002**: Sort state persists across **Period** dropdown changes and re-sorts immediately on click.

## Assumptions

- Text columns default to ascending (`A → Z`) on first click, while numeric columns default to descending (largest first).
- Consistent with Project Constitution Principle VI (Documentation Synchronization), `docs/features.md` will be updated to reflect that all columns in both tables are sortable.
