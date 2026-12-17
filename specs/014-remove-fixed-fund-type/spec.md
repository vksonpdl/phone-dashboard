# Feature Specification: Remove Fixed Fund-Type & Startup Migration

**Feature Branch**: `014-remove-fixed-fund-type`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "Fund-Type change for Fixed. Remove Fixed Fund-Type. If there is any record in table with Fixed Fund-Type, reassociate those to Emergency Fund - remove Fixed Fund-Type from type_of_fund table. There should be a python script to be created in a specific/folder subfolder which should be kicked in during the application startup."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reassociate Fixed Snapshots & Remove Fixed Fund-Type on Startup (Priority: P1)

An operator starts the Phone Dashboard application after updating it, and a startup migration task automatically reassociates any existing financial snapshots categorized under `Fixed` to `Emergency Fund` and removes `Fixed` from the `Type of Fund` lookup table so historical data is preserved without manual database intervention.

**Why this priority**: Existing `Fixed` records must be migrated before `Fixed` is deleted from the lookup table, and running automatically at startup prevents stale or orphaned categories.

**Independent Test**: Can be tested by starting the application against a database containing `Fixed` records and verifying that all `Fixed` snapshots now belong to `Emergency Fund`, `Fixed` no longer exists in the `Type of Fund` lookup table, and subsequent startups remain idempotent.

**Acceptance Scenarios**:

1. **Given** the `Type of Fund` lookup table contains `Fixed` and one or more financial snapshots reference `Fixed`, **When** the application starts, **Then** all `Fixed` snapshots are reassociated to `Emergency Fund` and `Fixed` is removed from `Type of Fund`.
2. **Given** `Fixed` has already been migrated and removed on an earlier startup, **When** the application starts again, **Then** the startup migration completes cleanly without errors or duplicate records.
3. **Given** the database is not configured or is temporarily unreachable during application startup, **When** the application starts, **Then** the startup migration fails gracefully (logging/skipping without crashing the rest of the dashboard).

---

### User Story 2 - Enforce Updated 5 Fund-Type List Across API & UI (Priority: P2)

A user interacting with the Finance Status Tracker API or `/finance-status` UI sees only the 5 active fund types (`Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`) in lookup dropdowns and validation, and new submissions attempting to use `Fixed` are rejected.

**Why this priority**: Keeping seed data, validation, and UI dropdowns synchronized prevents `Fixed` from being re-introduced after migration.

**Independent Test**: Can be tested by querying the lookup categories and submitting a snapshot with `Fixed`, verifying `Fixed` is absent from the returned fund types and rejected with a validation error.

**Acceptance Scenarios**:

1. **Given** the application has initialized, **When** a user views the `Type of Fund` dropdown in `/finance-status` or queries the lookup list, **Then** only `Savings`, `Emergency Fund`, `Kuri`, `Investment`, and `Debt` are returned.
2. **Given** a user submits a financial snapshot with `typeOfFund` set to `Fixed`, **When** the request is validated, **Then** the system rejects it with a validation error.

---

### Edge Cases

- What happens if a `(Year & Month, Asset Class/Type)` already has both an `Emergency Fund` record and a `Fixed` record? The migration must handle the uniqueness constraint cleanly (for example, merging/summing the `Fixed` balance into the existing `Emergency Fund` record before removing the `Fixed` row) rather than failing on a unique-key conflict.
- What happens if `Emergency Fund` does not yet exist in `Type of Fund` when the migration runs? The migration must ensure `Emergency Fund` exists before reassociating `Fixed` records.
- What happens when the application runs in an environment without PostgreSQL configured (e.g., laptop mode for other dashboard features)? Startup must succeed without crashing.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The predefined `Type of Fund` list MUST no longer include `Fixed`, leaving the 5 active fund types: `Savings`, `Emergency Fund`, `Kuri`, `Investment`, and `Debt`.
- **FR-002**: A dedicated startup migration script MUST reside in a dedicated migrations subfolder and MUST be invoked automatically during application startup.
- **FR-003**: The startup migration MUST run atomically (all-or-nothing within a transaction):
  1. Ensure `Emergency Fund` exists in `Type of Fund`.
  2. Reassociate any financial snapshots referencing `Fixed` to `Emergency Fund` (safely handling any `(Year & Month, Asset Class/Type)` collision with an existing `Emergency Fund` snapshot).
  3. Delete `Fixed` from `Type of Fund`.
- **FR-004**: The startup migration MUST be idempotent so running it repeatedly on subsequent startups has no adverse effect when `Fixed` is already absent.
- **FR-005**: If database configuration is missing or the database is unreachable at application startup, the startup migration MUST fail gracefully without preventing the rest of the application from starting.

### Key Entities

- **Startup Migration**: An idempotent startup task that migrates `Fixed` fund-type references to `Emergency Fund` and removes `Fixed` from `Type of Fund`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of existing `Fixed` financial snapshots are reassociated to `Emergency Fund` on first startup with zero data loss.
- **SC-002**: `Fixed` is absent from `Type of Fund` and rejected by validation 100% of the time after startup.
- **SC-003**: Application startup succeeds 100% of the time both when the database is reachable (idempotent migration) and when the database is unconfigured/unreachable.

## Assumptions

- When a `(Year & Month, Asset Class/Type)` already has both `Fixed` and `Emergency Fund` snapshots, summing the `Fixed` balance into the `Emergency Fund` snapshot and removing the `Fixed` snapshot preserves total net worth without violating uniqueness.
- Consistent with Project Constitution Principle VI (Documentation Synchronization), `docs/features.md`, `docs/api.md`, `docs/contributing.md`, and `specs/006-monthly-financial-status` references (if applicable) will be reviewed and updated (`docs/` and `README.md` updated to reflect 5 fund types and the `migrations/` startup script).
