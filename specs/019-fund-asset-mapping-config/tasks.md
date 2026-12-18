---

description: "Task list for Fund-to-Asset Mapping & Config Tab implementation"
---

# Tasks: Fund-to-Asset Mapping & Config Tab

**Input**: Design documents from `/specs/019-fund-asset-mapping-config/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/fund-asset-mapping-config.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Allowed Fund-to-Asset Mapping Enforcement & Discovery (Priority: P1) 🎯 MVP

**Goal**: Store allowed `(type_of_fund, asset_class_type)` mappings in PostgreSQL seeded with the 16 specified combinations, expose active mappings via `GET`, and reject unmapped or inactive pairs on `POST /api/v1/financial-status`

**Independent Test**: `GET /api/v1/financial-status/mappings` returns all 16 active seeded pairs; `POST /api/v1/financial-status` accepts valid active pairs and rejects unmapped or inactive pairs with `400`

- [X] T001 [US1] Add `is_active BOOLEAN NOT NULL DEFAULT TRUE` on `asset_class_type`, create `fund_asset_mapping` (`UNIQUE (type_of_fund_id, asset_class_type_id)`), and seed all 16 `FUND_ASSET_MAPPING_SEEDS` idempotently in `_ensure_schema()` in `modules/financial_status.py`
- [X] T002 [US1] Enforce `(typeOfFund, assetClassType)` mapping and `asset_class_type.is_active` validation in `POST /api/v1/financial-status` and filter `GET /api/v1/financial-status/lookups` to active asset classes in `modules/financial_status.py`
- [X] T003 [US1] Add `GET /api/v1/financial-status/mappings` (`?includeInactive=true|false`) endpoint in `modules/financial_status.py`
- [X] T004 [P] [US1] Add unit tests for the 16 seeded mappings, `GET /api/v1/financial-status/mappings`, and `POST` rejection of unmapped or inactive pairs in `tests/test_financial_status.py`

---

## Phase 2: User Story 2 - Summary Rename, Allowed Mapping Reference & Filtered Add Form (Priority: P2)

**Goal**: Rename **Index / Summary** to **Summary**, add **"Allowed Type of Fund - Asset Class / Type mapping"** above **Add New Record**, and dynamically filter/disable **Add New Record** per selected Period

**Independent Test**: First tab reads **Summary**; **Finance Summary Updater** displays **"Allowed Type of Fund - Asset Class / Type mapping"** above **Add New Record**; dropdowns exclude already-recorded/inactive pairs for the selected Period and disable with a message when none remain

- [X] T005 [US2] Rename `#tab-btn-summary` to `Summary` and add `#updater-allowed-mappings` section (`Allowed Type of Fund - Asset Class / Type mapping`) plus `#updater-add-empty-msg` above `#updater-add-form` in `static/finance-status.html`
- [X] T006 [P] [US2] Add styling for `.mapping-grid`, `.mapping-chip`, and disabled `#updater-add-form` state in `static/finance-status.css`
- [X] T007 [US2] Fetch `GET /api/v1/financial-status/mappings` in `static/finance-status.js`, render `#updater-allowed-mappings`, filter `#updater-add-fund` & `#updater-add-asset` to active unrecorded pairs for `state.updaterPeriod`, and disable **Add New Record** with a clear message when all allowed pairs exist

---

## Phase 3: User Story 3 - Config Mapping Tab (View, One-to-Many Add, Soft Delete & Re-activate) (Priority: P3)

**Goal**: Add **Config Mapping** tab and backend endpoints to view active & inactive mappings, add a new `Asset Class / Type` with one-to-many `Type of Fund` mappings, and soft delete / re-activate `Asset Class / Type` records

**Independent Test**: **Config Mapping** displays active and inactive mappings, adds a new `Asset Class / Type` mapped to multiple `Type of Fund` values, soft deletes an `Asset Class / Type` (hiding it from **Add New Record** while keeping it visible as inactive), and re-activates it

- [X] T008 [US3] Add `POST /api/v1/financial-status/mappings` (one-to-many `assetClassType` + `typeOfFunds`) and `PATCH /api/v1/financial-status/asset-classes/<int:asset_id>/status` (`isActive` toggle) endpoints in `modules/financial_status.py`
- [X] T009 [P] [US3] Add unit tests for `POST /api/v1/financial-status/mappings` and `PATCH /api/v1/financial-status/asset-classes/<id>/status` (soft delete & re-activate) in `tests/test_financial_status.py`
- [X] T010 [US3] Add `#tab-btn-config` (`Config Mapping`) and `#tab-config` (`#config-add-form`, `#config-asset-name`, `#config-fund-checkboxes`, `#config-mappings-body`) in `static/finance-status.html`
- [X] T011 [P] [US3] Add styling for `.checkbox-group` and `.status-badge` (`active` / `inactive`) in `static/finance-status.css`
- [X] T012 [US3] Implement **Config Mapping** load, one-to-many `POST /mappings`, and **Soft Delete** / **Re-activate** (`PATCH /asset-classes/<id>/status`) handlers in `static/finance-status.js`, refreshing both **Config Mapping** and **Finance Summary Updater**

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Update UI tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T013 [P] Update `tests/test_finance_status_ui.py` to assert `"Summary"`, `"Config Mapping"`, `"Allowed Type of Fund - Asset Class / Type mapping"`, `updater-allowed-mappings`, `config-add-form`, and `config-mappings-body`
- [X] T014 [P] Update `docs/api.md`, `docs/features.md`, and `README.md` to document mapping validation, new endpoints, **Summary** rename, **Finance Summary Updater** filtering, and **Config Mapping** tab
- [ ] T015 Run `python -m unittest discover -s tests` and validate against `specs/019-fund-asset-mapping-config/quickstart.md`

---

## Dependencies & Execution Order

- **Phase 1 (US1)**: `T001` → `T002` → `T003` sequentially in `modules/financial_status.py`; `T004` in parallel.
- **Phase 2 (US2)**: `T005`, `T006` in parallel, then `T007` (depends on `T003`, `T005`).
- **Phase 3 (US3)**: `T008` (after `T003`), `T009` (after `T004`), `T010` (after `T005`), `T011` (after `T006`), `T012` (after `T007`, `T008`, `T010`).
- **Phase 4 (Polish)**: `T013` and `T014` in parallel after `T012`; `T015` last.
