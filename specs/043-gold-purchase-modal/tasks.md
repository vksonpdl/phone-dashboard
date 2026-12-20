---

description: "Task list for Gold Purchase Modal & Auto-Calculated Weight"
---

# Tasks: Gold Purchase Modal & Auto-Calculated Weight

**Input**: Design documents from `/specs/043-gold-purchase-modal/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/gold-purchase-api.md`, `quickstart.md`

**Tests**: Included where existing test suites (`tests/test_gold_purchase.py`, `tests/test_finance_status_ui.py`) verify Gold Purchase modal controls, live calculation, and API validation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify existing Gold Purchase baseline before making targeted edits

- [X] T001 Inspect existing Gold Purchase backend and UI test baseline by running `tests.test_gold_purchase` and `tests.test_finance_status_ui` in `tests/test_gold_purchase.py` and `tests/test_finance_status_ui.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: No new database tables, dependencies, or shared middleware are needed; existing PostgreSQL `gold_purchase_entries` schema and `@finance_auth_required` decorator remain unchanged.

**Checkpoint**: Foundation ready — user story implementation can proceed directly.

---

## Phase 3: User Story 1 - Add Gold Purchase Modal Workflow (Priority: P1) 🎯 MVP

**Goal**: Remove the always-visible inline Add Gold Purchase form from the Gold Purchase tab, add an "Add Gold Purchase" button to the tab action bar, and move the form into a responsive pop-up modal (`#gold-add-modal`) supporting X, Cancel, Escape, backdrop dismissal, form reset, and auto-close + table/totals refresh on save.

**Independent Test**: Open the Gold Purchase tab while logged in, verify no inline Add Gold Purchase form is visible, click `#gold-open-add-modal-btn`, verify `#gold-add-modal` opens cleanly on desktop and mobile, test dismissal via Close (`×`), Cancel, Escape, and backdrop click (resetting fields), and verify a successful submit closes the modal, shows a success banner, and refreshes entries and totals without a full page reload.

### Implementation for User Story 1

- [X] T002 [P] [US1] Remove the inline `#gold-add-form` card from `#tab-gold`, add `<button id="gold-open-add-modal-btn" class="btn btn-primary" type="button">+ Add Gold Purchase</button>` to the Gold Purchase tab header/action bar, and add `#gold-add-modal` (using `.modal-backdrop` / `.modal-dialog.card` with header Close `×` `#gold-add-close-btn` and footer Cancel `#gold-add-cancel-btn`) in `static/finance-status.html`
- [X] T003 [P] [US1] Add responsive modal sizing (`.gold-add-modal-dialog`), modal header/close-button styles, and z-index layering so `#updater-confirm-modal` renders above `#gold-add-modal` on both desktop and mobile viewports in `static/finance-status.css`
- [X] T004 [US1] Implement `openGoldAddModal()` and `closeGoldAddModal()` in `static/finance-status.js` wired to `#gold-open-add-modal-btn`, `#gold-add-close-btn`, `#gold-add-cancel-btn`, backdrop click, `Escape` keydown, and post-save success (resetting `#gold-add-form`, showing the success banner on `#gold-status-banner`, and refreshing Gold Purchase entries and totals)

**Checkpoint**: User Story 1 delivers the complete on-demand Add Gold Purchase modal workflow.

---

## Phase 4: User Story 2 - Live Auto-Calculated Weight Inside the Modal (Priority: P1)

**Goal**: Remove the manual Weight (g) input from `#gold-add-form` inside `#gold-add-modal`, show a real-time read-only Weight (g) preview (`Purchase Amount / Gold Rate (Per Gram)` to 4 decimal places), validate `Purchase Amount > 0` and `Gold Rate (Per Gram) > 0` on the frontend, and omit `weightGrams` from the `POST /api/v1/finance/gold-purchase/entries` payload.

**Independent Test**: Open `#gold-add-modal`, verify no editable `#gold-add-weight` input exists, enter positive `Purchase Amount` and `Gold Rate (Per Gram)` values to confirm `#gold-add-weight-preview` updates live to 4 decimal places (`0.0000 g`), and verify zero/negative/empty values are blocked with a clear validation error.

### Implementation for User Story 2

- [X] T005 [P] [US2] Replace `<input id="gold-add-weight">` inside `#gold-add-modal` with a read-only preview element `<div id="gold-add-weight-preview" class="gold-weight-preview" aria-live="polite">0.0000 g</div>` in `static/finance-status.html`
- [X] T006 [P] [US2] Add `.gold-weight-preview` styling matching existing form controls and Light/Dark theme variables in `static/finance-status.css`
- [X] T007 [US2] Update `static/finance-status.js` to calculate and display `#gold-add-weight-preview` live (`computeAutoWeight` formatted to 4 decimals + ` g`, or `0.0000 g` on invalid/non-positive inputs), validate `purchaseDate`, `purchaseAmount > 0`, and `goldRate > 0` on submit (displaying a clear error banner in `#gold-add-modal` or `#gold-status-banner` without division by zero), and send `POST /api/v1/finance/gold-purchase/entries` without `weightGrams` while preserving session credentials and `X-CSRFToken`

**Checkpoint**: User Stories 1 and 2 deliver the modal UI with live auto-calculated weight and frontend validation.

---

## Phase 5: User Story 3 - Authoritative Server-Side Calculation, Validation & Continuity (Priority: P1)

**Goal**: Compute `weight_grams = round(purchase_amount / gold_rate, 4)` authoritatively on the server for both `POST` and `PUT` under `/api/v1/finance/gold-purchase/entries`, validate `purchaseAmount > 0` and `goldRate > 0` (HTTP 400 JSON otherwise), keep inline table row editing read-only for Weight (g), and verify via automated tests.

**Independent Test**: Run `tests.test_gold_purchase`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls`, and `tests.test_finance_auth` and confirm all assertions pass.

### Implementation for User Story 3

- [X] T008 [P] [US3] Update `_validate_entry_payload(data)` in `modules/gold_purchase.py` so `weight_grams = round(purchase_amount / gold_rate, 4)` is always computed server-side (ignoring any client-supplied `weightGrams`) after `_parse_positive_float` validates `purchaseAmount > 0` and `goldRate > 0`
- [X] T009 [US3] Update inline table row edit mode in `static/finance-status.js` so the Weight (g) cell stays read-only (updating its preview live when `inAmount` or `inRate` changes) and `PUT /api/v1/finance/gold-purchase/entries/<id>` omits `weightGrams`
- [X] T010 [P] [US3] Update `tests/test_gold_purchase.py` to verify `POST` and `PUT` without `weightGrams` compute `round(purchaseAmount / goldRate, 4)`, verify client-supplied `weightGrams` is overridden by the server calculation, and verify `0`, negative, missing, and non-numeric `purchaseAmount` or `goldRate` return HTTP 400 JSON
- [X] T011 [P] [US3] Update `test_gold_purchase_tab_position_and_controls` in `tests/test_finance_status_ui.py` to assert `#gold-open-add-modal-btn` and `#gold-add-modal` exist, `#gold-add-weight` is absent, `#gold-add-weight-preview` is present, and `static/finance-status.js` wires modal open/close/reset and live weight preview without sending `weightGrams`

**Checkpoint**: All user stories are complete and independently verified.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and full validation

- [X] T012 [P] Update `/api/v1/finance/gold-purchase/entries` documentation in `docs/api.md` to note that `weightGrams` is server-computed (`round(purchaseAmount / goldRate, 4)`) and omitted/optional in request payloads
- [X] T013 Run quickstart validation commands (`tests.test_gold_purchase`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_finance_status_theme_toggle_consistency`, `tests.test_finance_auth`) to verify all tests pass with zero regressions

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Run baseline check first (`T001`).
- **Foundational (Phase 2)**: Already satisfied by existing schema and auth middleware.
- **User Story 1 (Phase 3)**: `T002` and `T003` can run in parallel; `T004` depends on `T002`.
- **User Story 2 (Phase 4)**: `T005` (`static/finance-status.html`) and `T006` (`static/finance-status.css`) can run alongside `T002`/`T003`; `T007` (`static/finance-status.js`) depends on `T004`/`T005`.
- **User Story 3 (Phase 5)**: `T008` (`modules/gold_purchase.py`) can run in parallel with frontend tasks; `T009` follows `T007`; `T010` and `T011` run after `T008` and `T009` respectively.
- **Polish (Phase 6)**: `T012` can run in parallel; `T013` runs last after all edits.

### Parallel Opportunities

- `T002`/`T005` (`static/finance-status.html`), `T003`/`T006` (`static/finance-status.css`), and `T008` (`modules/gold_purchase.py`) touch independent files and can be executed in parallel.
- `T010` (`tests/test_gold_purchase.py`), `T011` (`tests/test_finance_status_ui.py`), and `T012` (`docs/api.md`) touch independent files and can run in parallel.

---

## Implementation Strategy

### MVP First (User Story 1 + User Story 2)

1. Run baseline check (`T001`).
2. Update HTML (`T002`, `T005`), CSS (`T003`, `T006`), and backend (`T008`) in parallel.
3. Update JS (`T004`, `T007`, `T009`) for modal lifecycle, live preview, validation, and inline row edit.

### Verification & Polish

4. Update tests (`T010`, `T011`) and API docs (`T012`) in parallel.
5. Execute `T013` to verify all automated tests pass.
