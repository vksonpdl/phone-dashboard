# Feature Specification: Monthly Financial Status Tracker

**Feature Branch**: `006-monthly-financial-status`

**Created**: 2026-12-17

**Status**: Draft

**Input**: GitHub Issue #8 (`https://github.com/vksonpdl/phone-dashboard/issues/8`): "Monthly Financial Status Tracker API"

## Clarifications

### Session 2026-12-17

- Q: Should this feature be implemented as a module inside the existing Python/Flask Phone Dashboard, or as a separate Spring Boot and PostgreSQL service? → A: Python/Flask Blueprint inside this repository connected to PostgreSQL via environment variables.
- Q: Should this feature provide only the backend API endpoints, or should it also include a new section in the Phone Dashboard web UI? → A: Backend API endpoints only (matches GitHub Issue #8 scope).
- Q: How should the application behave if PostgreSQL connection environment variables are missing or the database is temporarily unreachable? → A: Keep the dashboard running and return a clear error response when Financial Status endpoints are called without a reachable database.
- Q: When submitting a list of Financial Status records in a single request, how should validation errors or duplicate conflicts in one item be handled? → A: All-or-nothing (if any item in the list fails validation or is a duplicate, reject and roll back the entire batch).
- Q: Should the create operation (`POST /api/v1/financial-status`) accept only a list of records, or accept both a single record and a list of records? → A: List only (always require a non-empty list of Financial Status records).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Record Monthly Financial Snapshots (Priority: P1)

A user wants to record one or more monthly financial status snapshots in a single batch submission—each for a specific year-month, fund type, and asset class/type, including positive balances for assets and negative balances for liabilities or debts—so they can track their net financial position over time.

**Why this priority**: Recording valid, deduplicated monthly snapshots is the core capability upon which all viewing, updating, and reporting depend.

**Independent Test**: Can be fully tested by submitting a non-empty list of snapshots with valid `YYYY-MM` periods, predefined fund types, predefined asset classes/types, and positive, zero, or negative monetary balances, and verifying all are stored atomically with creation and last-updated timestamps.

**Acceptance Scenarios**:

1. **Given** the predefined fund types and asset classes are available, **When** a user submits a list containing snapshots (e.g., period `2026-12`, fund type `Savings`, asset class `HDFC`, balance `150000`, and fund type `Debt`, asset class `Credit Card`, balance `-50000`), **Then** all snapshots in the list are saved atomically with unique identifiers and matching creation and last-updated timestamps.
2. **Given** a snapshot already exists for a `(Year & Month, Type of Fund, Asset Class/Type)` combination (or two items in the same submitted list share that combination), **When** a user submits the list, **Then** the entire batch is rejected with a conflict error and no records from the batch are saved.
3. **Given** a user submits an empty list or a non-list payload, **When** the request is validated, **Then** the system rejects it with a clear validation error.

---

### User Story 2 - Retrieve & Filter Financial Snapshots (Priority: P2)

A user wants to view previously recorded financial snapshots—either individually or filtered by reporting period, fund type, or asset class—and view the predefined lookup options for fund types and asset classes.

**Why this priority**: Users need to inspect their recorded balances and see valid categories before entering or updating data.

**Independent Test**: Can be tested by retrieving recorded snapshots (all, by identifier, or filtered by period/fund type/asset class) and verifying the returned balances, categories, and timestamps match what was stored.

**Acceptance Scenarios**:

1. **Given** multiple monthly snapshots have been recorded across different months and fund types, **When** a user requests snapshots filtered by a specific `YYYY-MM` period, **Then** only snapshots for that period are returned.
2. **Given** a user requests a specific snapshot by its identifier, **When** that snapshot exists, **Then** its full details (period, fund type, asset class, balance, and timestamps) are returned.
3. **Given** a user requests a snapshot that does not exist, **When** the lookup completes, **Then** the system returns a clear not-found error.

---

### User Story 3 - Update & Delete Financial Snapshots (Priority: P3)

A user wants to correct or update an existing monthly snapshot's balance or category, or remove an erroneous snapshot, while keeping audit timestamps accurate and preserving uniqueness rules.

**Why this priority**: Real-world financial tracking requires correcting entry mistakes and removing obsolete or test entries without corrupting historical records.

**Independent Test**: Can be tested by updating an existing snapshot's balance (confirming `last_updated_time` advances while `created_date_time` stays unchanged) and deleting a snapshot (confirming it is no longer retrievable).

**Acceptance Scenarios**:

1. **Given** an existing snapshot, **When** a user updates its balance from `150000` to `165000`, **Then** the new balance is saved, the last-updated timestamp is refreshed, and the original creation timestamp is preserved.
2. **Given** an existing snapshot, **When** a user updates its period, fund type, or asset class to a combination that already exists on another snapshot, **Then** the system rejects the update to preserve uniqueness.
3. **Given** an existing snapshot, **When** a user deletes it, **Then** the snapshot is removed and subsequent retrieval attempts return a not-found error.

---

### Edge Cases

- What happens when a user submits an invalid period format (not `YYYY-MM`, e.g., `2026-13`, `12-2026`, or empty)? The system must reject the request with a validation error.
- What happens when a user submits a `Type of Fund` or `Asset Class/Type` that is not in the predefined lookup lists? The system must reject the request with a validation error rather than creating ad-hoc categories.
- What happens when a user submits a zero balance (`0`) or a very large positive/negative integer balance? The system must accept and store `0` and 64-bit signed integer values accurately.
- What happens when required fields (`yearMonth`, `typeOfFund`, `assetClassType`, `financialStatus`) are missing or null? The system must reject the request with a clear validation error.
- What happens when a batch creation request contains an empty list or two items with the same `(Year & Month, Type of Fund, Asset Class/Type)` combination? The system must reject the entire request with a validation or conflict error and persist no records.
- What happens when database configuration is missing or the database is unreachable? The rest of the application must remain operational, and Financial Status requests must return a clear service-unavailable error response.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST allow users to create monthly financial status snapshots by submitting a non-empty list of snapshot records (rejecting empty lists and non-list inputs), each containing a reporting period (`YYYY-MM`), a `Type of Fund`, an `Asset Class/Type`, and a signed integer monetary balance (`financialStatus`), processed atomically (all-or-nothing: if any item fails validation, conflicts with an existing record, or duplicates another item in the same batch, the entire batch is rejected and rolled back).
- **FR-002**: The system MUST validate `Type of Fund` against the predefined set of 6 fund types: `Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, and `Fixed`.
- **FR-003**: The system MUST validate `Asset Class/Type` against the predefined set of 12 asset classes: `Kunhimangalam Service Bank`, `Madai Service Bank`, `HDFC`, `SBI`, `Mutual Fund`, `Kuri`, `Stock`, `SVG`, `Physical Gold`, `NPS`, `Provident Fund`, and `Credit Card`.
- **FR-004**: The system MUST enforce uniqueness per `(Year & Month, Type of Fund, Asset Class/Type)` combination across both creation and update operations, rejecting duplicates with a conflict error.
- **FR-005**: The system MUST support positive, zero, and negative whole-number monetary values (64-bit signed integer range) to represent both assets and liabilities/debts.
- **FR-006**: The system MUST automatically record a creation timestamp when a snapshot is created and refresh a last-updated timestamp whenever the snapshot is modified, without overwriting the original creation timestamp.
- **FR-007**: The system MUST allow users to retrieve snapshots (individual lookup by identifier and listing with optional filtering by `Year & Month`, `Type of Fund`, and `Asset Class/Type`).
- **FR-008**: The system MUST allow users to update an existing snapshot's fields (subject to validation and uniqueness rules) and delete an existing snapshot by identifier, returning a not-found error when the identifier does not exist.
- **FR-009**: The system MUST initialize and seed the predefined `Type of Fund` and `Asset Class/Type` lookup values automatically so the tracker is ready for use without manual data entry.
- **FR-010**: The system MUST validate reporting periods strictly as `YYYY-MM` (4-digit year and valid month `01`–`12`) and reject malformed or missing required inputs.
- **FR-011**: The system MUST handle missing database configuration or database connection failures gracefully per request without preventing the rest of the application from starting or serving other features.

### Key Entities

- **Financial Status Snapshot**: A monthly balance record uniquely identified by `(Year & Month, Type of Fund, Asset Class/Type)`, containing a signed integer monetary balance, creation timestamp, and last-updated timestamp.
- **Type of Fund**: A predefined, uniquely named lookup category classifying the purpose of funds (`Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, `Fixed`).
- **Asset Class/Type**: A predefined, uniquely named lookup category classifying the specific account, institution, or instrument (`Kunhimangalam Service Bank`, `Madai Service Bank`, `HDFC`, `SBI`, `Mutual Fund`, `Kuri`, `Stock`, `SVG`, `Physical Gold`, `NPS`, `Provident Fund`, `Credit Card`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can record a batch of monthly financial snapshots (via a non-empty list), as well as retrieve, update, and delete snapshots, in a single request per operation with immediate atomic persistence.
- **SC-002**: 100% of duplicate `(Year & Month, Type of Fund, Asset Class/Type)` submissions and unrecognized lookup values are rejected before storage.
- **SC-003**: 100% of predefined fund types (6) and asset classes (12) are available immediately after system initialization.
- **SC-004**: Negative, zero, and positive balances are stored and returned with exact integer precision (zero rounding or sign loss).

## Assumptions

- Monetary balances (`financialStatus`) are stored as whole-number signed integers (`Long` / 64-bit integer) in the user's primary currency, as specified in GitHub Issue #8.
- Predefined `Type of Fund` and `Asset Class/Type` lists are fixed seed data per Issue #8; dynamic creation of new lookup categories via user requests is out of scope for this feature.
- The feature will be implemented as a Python/Flask Blueprint within this repository connected to PostgreSQL using environment-variable configuration (requiring explicit dependency justification for a PostgreSQL driver during `/speckit-plan` under Constitution Principle IV).
- Scope is limited to backend API endpoints only; adding a web UI section to the dashboard is out of scope for this feature.
- Consistent with Project Constitution Principle VI (Documentation Synchronization), implementing this feature will require reviewing and updating project documentation (`README.md`, `docs/features.md`, `docs/api.md`, `docs/contributing.md`).
