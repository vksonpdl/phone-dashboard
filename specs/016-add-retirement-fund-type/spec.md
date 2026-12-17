# Feature Specification: Add Retirement Fund Type

**Feature Branch**: `016-add-retirement-fund-type`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "create a new 'type_of_fund' called Retirement Fund and enhance the API/UI to support this new type_of_fund"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Support Retirement Fund in Financial Status Lookup & Records (Priority: P1)

A user managing monthly financial snapshots needs `Retirement Fund` available as a first-class `Type of Fund` option so retirement holdings (such as NPS, Provident Fund, and retirement mutual funds) can be recorded, retrieved, and updated separately from general investments.

**Why this priority**: Without `Retirement Fund` in the canonical fund-type list and record validation, users cannot store or query retirement balances under their own fund category.

**Independent Test**: Can be tested by retrieving the available fund-type lookups and verifying `Retirement Fund` is included, then creating, retrieving, and updating a snapshot with `typeOfFund` set to `Retirement Fund`.

**Acceptance Scenarios**:

1. **Given** the application initializes or serves fund-type lookups, **When** a user or client requests available `Type of Fund` values, **Then** `Retirement Fund` is returned alongside `Savings`, `Emergency Fund`, `Kuri`, `Investment`, and `Debt`.
2. **Given** a valid period, asset class, and integer balance, **When** a user submits or updates a financial status snapshot with `Type of Fund` = `Retirement Fund`, **Then** the system accepts and persists the record and returns it in subsequent queries.

---

### User Story 2 - Display Retirement Fund in Finance Status Tracker UI (Priority: P2)

A user viewing the Finance Status Tracker needs `Retirement Fund` to appear cleanly across both **Index / Summary** and **Finance Summary Updater** so retirement progress is visible in charts, summaries, and monthly entry workflows.

**Why this priority**: Recording `Retirement Fund` snapshots is only actionable if the dashboard visualizes, aggregates, and allows editing them consistently alongside other fund types.

**Independent Test**: Can be tested by opening the Finance Status Tracker, verifying `Retirement Fund` appears in the **Finance Summary Updater** `Type of Fund` dropdown, adding a `Retirement Fund` record, and verifying it renders with a distinct color in **Fund-Type Allocation**, **Fund-Type Progress Over Time**, **Fund-Type Progress**, and **Asset Class Breakdown**.

**Acceptance Scenarios**:

1. **Given** the user opens **Finance Summary Updater**, **When** the `Type of Fund` dropdown is populated, **Then** `Retirement Fund` is selectable for adding new records.
2. **Given** at least one `Retirement Fund` snapshot exists for a period, **When** the user views **Index / Summary**, **Then** `Retirement Fund` is included in Gross Assets and Net Worth totals, appears in **Fund-Type Progress** and **Asset Class Breakdown**, and displays with a dedicated, consistent color in both **Fund-Type Allocation** and **Fund-Type Progress Over Time**.

---

### Edge Cases

- **Idempotent Seeding**: Re-running initialization on an existing database where `Retirement Fund` already exists must not create duplicate entries or fail.
- **Periods Without Retirement Fund Data**: Viewing a period with no `Retirement Fund` snapshots must render **Index / Summary** and **Finance Summary Updater** normally, omitting `Retirement Fund` from that period's allocation/table and marking missing months as gaps in the trend chart.
- **Zero or Negative Values**: If a `Retirement Fund` record has a zero or negative balance, **Fund-Type Allocation** excludes non-positive categories with the standard explanatory note while **Fund-Type Progress** and **Net Worth** still include it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST include `Retirement Fund` in the canonical set of `Type of Fund` lookup values seeded automatically on initialization.
- **FR-002**: System MUST return `Retirement Fund` in fund-type lookup responses and accept `Retirement Fund` when creating or updating financial status records.
- **FR-003**: System MUST treat `Retirement Fund` as an asset-side fund type in summary rollups (included in Gross Assets and Net Worth, not Total Liabilities).
- **FR-004**: System MUST display `Retirement Fund` in **Finance Summary Updater** (`Type of Fund` dropdown and records table) and **Index / Summary** (summary cards, **Fund-Type Progress**, **Asset Class Breakdown**, **Fund-Type Allocation** chart, and **Fund-Type Progress Over Time** chart) with a dedicated, distinct color.
- **FR-005**: System MUST preserve all existing `Type of Fund` categories (`Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`) and ensure seeding `Retirement Fund` is idempotent.

### Key Entities *(include if feature involves data)*

- **Type of Fund**: Canonical fund classification lookup containing `Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, and `Retirement Fund`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `Retirement Fund` is available in 100% of fund-type lookup queries and accepted on 100% of valid snapshot create/update requests immediately after startup or initialization.
- **SC-002**: Adding a `Retirement Fund` snapshot in **Finance Summary Updater** updates **Index / Summary** cards, tables, and both charts within a single refresh cycle with a distinct, consistent series color.
- **SC-003**: Existing automated tests continue to pass alongside new verification covering `Retirement Fund` lookup seeding, record persistence, and UI color/support.

## Assumptions

- `Retirement Fund` is an asset-side category (only `Debt` is classified as a liability in summary calculations).
- Existing databases receive the new `Retirement Fund` lookup row automatically during normal seed initialization without requiring manual database intervention.
- Documentation (`README.md` and `docs/features.md`) will be updated alongside implementation per project governance.
