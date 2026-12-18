# Feature Specification: Fund-to-Asset Mapping & Config Tab

**Feature Branch**: `019-fund-asset-mapping-config`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Update the Finance Status Tracker with: Database Mapping & Validation on POST /api/v1/financial-status (seeded with 16 allowed type_of_fund to asset_class_type mappings, rejecting invalid or inactive combinations); Expose GET API for Allowed Mappings; Enhance Add New Record in Finance Summary Updater (dynamic filtering by selected Type of Fund, exclude existing combinations for selected Period, disable Add New Record with message when all allowed combinations exist); Add 'Allowed Type of Fund - Asset Class / Type mapping' section above Add New Record; Rename Summary Tab to 'Summary'; Create new 'Config Mapping' tab (view active & inactive mappings, add new Asset Class / Type with one-to-many Type of Fund mappings, soft delete and re-activate Asset Class / Type)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Allowed Fund-to-Asset Mapping Enforcement & Discovery (Priority: P1)

A user or client submitting financial status snapshots needs the system to store allowed `Type of Fund` to `Asset Class / Type` combinations in the database, expose active allowed mappings for lookup, and reject invalid or inactive combinations on creation with a clear error message.

**Why this priority**: Database-backed mapping validation is the foundation for preventing invalid fund/asset pairings and powering all dynamic UI dropdowns.

**Independent Test**: Can be tested by retrieving allowed mappings and verifying all 16 seeded combinations are active, then submitting valid and invalid/inactive `(typeOfFund, assetClassType)` combinations and verifying valid ones succeed while invalid/inactive ones are rejected with a clear error.

**Acceptance Scenarios**:

1. **Given** the database initializes, **When** allowed mappings are queried, **Then** all 16 seeded active `(Type of Fund, Asset Class / Type)` combinations are returned.
2. **Given** a snapshot submission with an unmapped or inactive `(Type of Fund, Asset Class / Type)` combination, **When** the system validates the request, **Then** it rejects the request with a clear validation error without modifying existing records.

---

### User Story 2 - Summary Rename, Allowed Mapping Reference & Filtered Add Form (Priority: P2)

A user working in the Finance Status Tracker wants the first tab renamed to **Summary**, and wants **Finance Summary Updater** to display an **"Allowed Type of Fund - Asset Class / Type mapping"** section above **Add New Record** while dynamically filtering **Add New Record** dropdowns to only valid, active, and not-yet-recorded combinations for the selected Period.

**Why this priority**: Dynamic filtering eliminates duplicate-entry mistakes and guides the user to only the remaining valid combinations for the active month.

**Independent Test**: Can be tested by opening `/finance-status`, verifying the first tab is **Summary**, opening **Finance Summary Updater**, verifying the **"Allowed Type of Fund - Asset Class / Type mapping"** section displays active mappings, selecting a `Type of Fund` and verifying only matching active & unrecorded `Asset Class / Type` options appear, and verifying **Add New Record** disables with a message when all allowed combinations exist for the selected Period.

**Acceptance Scenarios**:

1. **Given** the user opens **Finance Summary Updater** for a selected Period, **When** the user chooses a `Type of Fund`, **Then** the `Asset Class / Type` dropdown only lists active mapped asset classes that do not already have a record for that `(Period, Type of Fund, Asset Class / Type)`.
2. **Given** every active allowed `(Type of Fund, Asset Class / Type)` combination already exists for the selected Period, **When** **Finance Summary Updater** loads or refreshes that Period, **Then** **Add New Record** is disabled and displays an explanatory message.

---

### User Story 3 - Config Mapping Tab (View, One-to-Many Add, Soft Delete & Re-activate) (Priority: P3)

A user wants a **Config Mapping** tab to view all configured mappings (including active and inactive status), add a new `Asset Class / Type` mapped to one or more `Type of Fund` categories, soft delete an existing `Asset Class / Type` (marking it inactive without deleting historical data), and re-activate a soft-deleted `Asset Class / Type` for future use.

**Why this priority**: Self-service mapping management lets the user evolve their portfolio categories without code changes while preserving historical records via soft deletion.

**Independent Test**: Can be tested in **Config Mapping** by viewing active/inactive mappings, adding a new `Asset Class / Type` mapped to multiple `Type of Fund` values, soft deleting an `Asset Class / Type` and confirming it disappears from **Add New Record** while remaining visible as inactive in **Config Mapping**, and re-activating it to restore availability.

**Acceptance Scenarios**:

1. **Given** the user opens **Config Mapping** and enters a new `Asset Class / Type` with multiple selected `Type of Fund` values, **When** submitted, **Then** the new asset class and all selected mappings are saved as active and immediately available in **Finance Summary Updater**.
2. **Given** an active `Asset Class / Type` in **Config Mapping**, **When** the user soft deletes it, **Then** it is marked inactive in the database, remains visible as inactive in **Config Mapping**, is excluded from **Add New Record** and rejected for new entries, and historical snapshots remain intact; clicking **Re-activate** restores it to active status.

---

### Edge Cases

- **Historical Records with Soft-Deleted Asset Class**: Existing records in **Summary** and **Finance Summary Updater** (`Records Table`) referencing a soft-deleted `Asset Class / Type` must remain visible and editable/deletable for historical accuracy; only new additions (`POST`) and **Add New Record** dropdowns exclude inactive asset classes.
- **No Valid Fund Types Left for Period**: When a `Type of Fund` has all its mapped asset classes already recorded for the selected Period, that `Type of Fund` is excluded from the **Add New Record** `Type of Fund` dropdown so the user cannot select a dead-end option.
- **Duplicate Mapping / Duplicate Asset Class**: Adding an `Asset Class / Type` that already exists (or without selecting at least one `Type of Fund`) returns a clear validation error without partial saves.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST store allowed `(Type of Fund, Asset Class / Type)` mappings in a database table seeded idempotently with the 16 specified combinations (`Savings`: `Kunhimangalam Service Bank`, `Madai Service Bank`, `HDFC`, `SBI`; `Emergency Fund`: `Mutual Fund`, `Kunhimangalam Service Bank`, `HDFC`; `Kuri`: `Kuri`; `Investment`: `Mutual Fund`, `Stock`, `SVG`, `Physical Gold`; `Retirement Fund`: `Mutual Fund`, `NPS`, `Provident Fund`; `Debt`: `Credit Card`).
- **FR-002**: System MUST support an active/inactive status flag on `asset_class_type` (defaulting to active) so asset classes can be soft deleted and re-activated without deleting historical snapshots.
- **FR-003**: System MUST validate incoming snapshot creation requests against the mapping table and active status, rejecting unmapped or inactive combinations with a clear error message.
- **FR-004**: System MUST expose endpoints to retrieve allowed active mappings (and all mappings with active/inactive status for **Config Mapping**), create a new `Asset Class / Type` with one-to-many `Type of Fund` mappings, and soft delete / re-activate an `Asset Class / Type`.
- **FR-005**: System MUST rename the `"Index / Summary"` tab to `"Summary"`.
- **FR-006**: **Finance Summary Updater** MUST include an **"Allowed Type of Fund - Asset Class / Type mapping"** section directly above **Add New Record** displaying all active allowed mappings from the database.
- **FR-007**: **Add New Record** MUST dynamically filter `Type of Fund` and `Asset Class / Type` options to only active mapped combinations not already present for the selected Period, and disable **Add New Record** with a clear message when no addable combinations remain for that Period.
- **FR-008**: System MUST provide a **Config Mapping** tab to view all mappings (active and inactive), add a new `Asset Class / Type` mapped to one or more `Type of Fund` values, soft delete an active `Asset Class / Type`, and re-activate an inactive `Asset Class / Type`.

### Key Entities *(include if feature involves data)*

- **Asset Class Type**: Lookup entity with `id`, `name`, and `is_active` boolean flag.
- **Fund Asset Mapping**: Junction/mapping entity linking `(type_of_fund_id, asset_class_type_id)` uniquely to define valid portfolio combinations.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of `POST` snapshot requests with unmapped or inactive `(Type of Fund, Asset Class / Type)` pairs are rejected with a clear error, while all 16 seeded active pairs are accepted.
- **SC-002**: **Add New Record** never offers an already-recorded or inactive combination for the selected Period and disables cleanly when 0 addable combinations remain.
- **SC-003**: Users can add a one-to-many `Asset Class / Type`, soft delete it, and re-activate it from **Config Mapping** with immediate reflection in **Finance Summary Updater** and zero loss of historical records.
- **SC-004**: All automated backend and UI tests pass after implementation.

## Assumptions

- Updating an existing historical record's balance (`PUT /api/v1/financial-status/<id>`) continues to work even if its `Asset Class / Type` was later soft deleted, so historical corrections remain possible.
- Existing `ASSET_CLASS_TYPE_SEEDS` (all 12 asset classes) remain active by default when the `is_active` column is added to existing databases.
- Documentation (`docs/features.md`, `docs/api.md`, `README.md`) will be updated alongside implementation per project governance.
