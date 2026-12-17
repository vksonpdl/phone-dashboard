---

description: "Task list for Add Retirement Fund Type implementation"
---

# Tasks: Add Retirement Fund Type

**Input**: Design documents from `/specs/016-add-retirement-fund-type/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/retirement-fund-type.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Support Retirement Fund in Financial Status Lookup & Records (Priority: P1) 🎯 MVP

**Goal**: Add `Retirement Fund` to the canonical `Type of Fund` lookup values so it is seeded idempotently, returned by lookups, and accepted on snapshot create/update requests

**Independent Test**: `GET /api/v1/financial-status/lookups` includes `"Retirement Fund"`, and `POST`/`PUT` requests with `typeOfFund: "Retirement Fund"` succeed

- [X] T001 [US1] Add `"Retirement Fund"` to `TYPE_OF_FUND_SEEDS` (alongside `Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`) in `modules/financial_status.py`
- [X] T002 [P] [US1] Add unit test coverage verifying `"Retirement Fund"` in `GET /api/v1/financial-status/lookups` and `POST`/`PUT` acceptance in `tests/test_financial_status.py`

---

## Phase 2: User Story 2 - Display Retirement Fund in Finance Status Tracker UI (Priority: P2)

**Goal**: Ensure `Retirement Fund` renders with a dedicated, consistent color in **Index / Summary** charts and displays across **Finance Summary Updater** and **Index / Summary**

**Independent Test**: Opening `/finance-status` shows `Retirement Fund` in `#updater-add-fund`, and `Retirement Fund` snapshots render in Gross Assets/Net Worth, tables, and both SVG charts with `#06b6d4`

- [X] T003 [P] [US2] Add `"Retirement Fund": "#06b6d4"` to `FUND_COLORS` in `static/finance-status.js`

---

## Phase 3: Polish & Documentation Synchronization

**Purpose**: Synchronize documentation per Constitution Principle VI and run full validation

- [X] T004 [P] Update `docs/features.md` to list all 6 predefined `Type of Fund` values (`Savings`, `Emergency Fund`, `Kuri`, `Investment`, `Debt`, `Retirement Fund`)
- [ ] T005 Run `python -m unittest discover -s tests` and validate against `specs/016-add-retirement-fund-type/quickstart.md`

---

## Dependencies & Execution Order

- **Phase 1 (US1)**: `T001` and `T002` can run in parallel (different files); completes MVP backend support.
- **Phase 2 (US2)**: `T003` can run in parallel with Phase 1 (independent file `static/finance-status.js`).
- **Phase 3 (Polish)**: `T004` can run in parallel; `T005` runs after `T001`–`T004`.

## Parallel Example

```text
T001 (modules/financial_status.py) | T002 (tests/test_financial_status.py) | T003 (static/finance-status.js) | T004 (docs/features.md)
```

## Implementation Strategy

- **MVP First**: Complete `T001`–`T002` to enable `Retirement Fund` in the API and database seeding.
- **Incremental Delivery**: Complete `T003` for dedicated chart color support, then `T004`–`T005` for documentation and validation.
