---

description: "Task list for Gold Purchase Auto-Calculated Weight"
---

# Tasks: Gold Purchase Auto-Calculated Weight

**Input**: Design documents from `/specs/042-gold-weight-auto-calc/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/gold-purchase-api.md`, `quickstart.md`

**Tests**: Included where existing test suites (`tests/test_gold_purchase.py`, `tests/test_finance_status_ui.py`) assert Gold Purchase form controls and API behavior.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify existing Gold Purchase baseline before making targeted edits

- [ ] T001 Inspect existing Gold Purchase backend and UI test baseline by running `tests.test_gold_purchase` and `tests.test_finance_status_ui` in `tests/test_gold_purchase.py` and `tests/test_finance_status_ui.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: No new database tables, dependencies, or shared middleware are needed; existing PostgreSQL `gold_purchase_entries` schema and `@finance_auth_required` decorator remain unchanged.

**Checkpoint**: Foundation ready — user story implementation can proceed directly.

---

## Phase 3: User Story 1 - Live Weight Preview Without Manual Entry (Priority: P1) 🎯 MVP

**Goal**: Remove the editable Weight (g) input box from the Add Gold Purchase form and replace it with a live read-only calculated preview (`Purchase Amount / Gold Rate (Per Gram)` formatted to 4 decimal places).

**Independent Test**: Open the Gold Purchase tab while logged in, confirm no editable `#gold-add-weight` input exists, enter positive numbers for Purchase Amount and Gold Rate (Per Gram), and confirm `#gold-add-weight-preview` updates immediately to `<value> g` (4 decimals) or `0.0000 g` when inputs are empty/invalid.

### Implementation for User Story 1

- [ ] T002 [P] [US1] Replace the editable `<input id="gold-add-weight" ...>` field with a read-only live preview element `<div id="gold-add-weight-preview" class="gold-weight-preview" aria-live="polite">0.0000 g</div>` inside `#gold-add-form` in `static/finance-status.html`
- [ ] T003 [P] [US1] Add styling for `.gold-weight-preview` matching form input height, borders, and Light/Dark theme variables in `static/style.css`
- [ ] T004 [US1] Update `static/finance-status.js` to reference `gold-add-weight-preview` instead of `gold-add-weight`, compute `computeAutoWeight(goldAddAmount.value, goldAddRate.value)` on `input` events, format positive results to 4 decimal places (`<value> g`), display `0.0000 g` when either input is missing/zero/negative/non-numeric, and reset the preview on `goldAddForm.reset()`

**Checkpoint**: User Story 1 delivers a read-only live Weight (g) preview with no manual weight input in the Add Gold Purchase form.

---

## Phase 4: User Story 2 - Authoritative Server-Side Weight Calculation & Validation (Priority: P1)

**Goal**: Validate `purchaseAmount > 0` and `goldRate > 0` on both frontend and backend, omit `weightGrams` from the frontend submission payload, and authoritatively compute `weight_grams = round(purchase_amount / gold_rate, 4)` on the server for both `POST` and `PUT` under `/api/v1/finance/gold-purchase/entries`.

**Independent Test**: Submit `POST` and `PUT` requests to `/api/v1/finance/gold-purchase/entries` without `weightGrams` (and with tampered `weightGrams`), verify `round(purchaseAmount / goldRate, 4)` is persisted and returned, and verify zero, negative, missing, or non-numeric `purchaseAmount`/`goldRate` returns HTTP 400 JSON.

### Implementation for User Story 2

- [ ] T005 [P] [US2] Update `_validate_entry_payload(data)` in `modules/gold_purchase.py` so `weight_grams = round(purchase_amount / gold_rate, 4)` is always computed server-side (ignoring any client-supplied `weightGrams`) after `_parse_positive_float` validates `purchaseAmount > 0` and `goldRate > 0`
- [ ] T006 [US2] Update the `goldAddForm` submit handler in `static/finance-status.js` to validate `purchaseDate`, `purchaseAmount > 0`, and `goldRate > 0` (preventing division by zero and showing a clear error banner when invalid), display the computed weight in the `confirmAction` prompt, and submit the `POST /api/v1/finance/gold-purchase/entries` JSON payload without `weightGrams` while keeping `X-CSRFToken` and session credentials
- [ ] T007 [US2] Update `tests/test_gold_purchase.py` to verify `POST` and `PUT` without `weightGrams` compute `round(purchaseAmount / goldRate, 4)`, verify client-supplied `weightGrams` is overridden by the server calculation, and verify `0`, negative, missing, and non-numeric `purchaseAmount` or `goldRate` return HTTP 400 JSON

**Checkpoint**: User Stories 1 and 2 work together end-to-end with authoritative server calculation and full client/server validation.

---

## Phase 5: User Story 3 - Continuity of Gold Purchase History, Totals, and Security (Priority: P2)

**Goal**: Ensure inline row editing in the Gold Purchase Details table recalculates weight without manual weight entry, summary totals remain accurate, and UI/auth regression tests pass.

**Independent Test**: Edit an existing Gold Purchase row's amount or rate in the table, save via the confirmation dialog, verify the row weight and total weight summary recalculate accurately, and run `tests.test_finance_status_ui`, `tests.test_gold_purchase`, and `tests.test_finance_auth`.

### Implementation for User Story 3

- [ ] T008 [US3] Update inline table row edit mode in `static/finance-status.js` so the Weight (g) cell remains read-only (updating its preview live when `inAmount` or `inRate` changes) and the `PUT /api/v1/finance/gold-purchase/entries/<id>` payload omits `weightGrams`
- [ ] T009 [US3] Update `test_gold_purchase_tab_position_and_controls` in `tests/test_finance_status_ui.py` to assert `#gold-add-weight` is absent, `#gold-add-weight-preview` is present, and `static/finance-status.js` performs live preview calculation without sending `weightGrams`

**Checkpoint**: All three user stories are complete and verified against existing totals, confirmation dialogs, and security protections.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and full validation

- [ ] T010 [P] Update `/api/v1/finance/gold-purchase/entries` documentation in `docs/api.md` to note that `weightGrams` is server-computed (`round(purchaseAmount / goldRate, 4)`) and omitted/optional in request payloads
- [ ] T011 Run quickstart validation commands (`tests.test_gold_purchase`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls`, `tests.test_finance_auth`) to verify all tests pass with zero regressions

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — run baseline check first.
- **Foundational (Phase 2)**: Already satisfied by existing schema and auth middleware.
- **User Story 1 (Phase 3)**: T002 and T003 can run in parallel; T004 depends on T002.
- **User Story 2 (Phase 4)**: T005 (`modules/gold_purchase.py`) can run in parallel with T002/T003/T004; T006 depends on T004; T007 depends on T005.
- **User Story 3 (Phase 5)**: T008 depends on T004/T005; T009 depends on T002/T004/T008.
- **Polish (Phase 6)**: T010 can run in parallel; T011 runs last after all edits.

### Parallel Opportunities

- `T002` (`static/finance-status.html`), `T003` (`static/style.css`), and `T005` (`modules/gold_purchase.py`) modify separate files and can be executed in parallel.
- `T010` (`docs/api.md`) can be updated in parallel with `T007`/`T009`.

---

## Implementation Strategy

### MVP First (User Story 1 + User Story 2)

1. Complete Phase 1 baseline check (`T001`).
2. Execute `T002`, `T003`, and `T005` in parallel, then `T004` and `T006` in `static/finance-status.js`.
3. Validate with `T007` (`tests/test_gold_purchase.py`).

### Incremental Delivery

4. Complete User Story 3 (`T008`, `T009`) for inline row edit consistency and UI test coverage.
5. Complete Polish (`T010`, `T011`) to synchronize `docs/api.md` and run the full test suite.
