---

description: "Task list for Config Mapping & Summary Updater Creation Modals"
---

# Tasks: Config Mapping & Summary Updater Creation Modals

**Input**: Design documents from `/specs/044-finance-creation-modals/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/finance-creation-modals-ui.md`, `quickstart.md`

**Tests**: Included in `tests/test_finance_status_ui.py` to verify action buttons, modal markup, dismissal controls, and banner safety.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup & Baseline

- [X] T001 Verify existing Finance Status UI & auth baseline tests in `tests/test_finance_status_ui.py` and `tests/test_finance_auth.py`

---

## Phase 2: Foundational (Shared Modal Infrastructure)

- [X] T002 [P] Add shared `.creation-modal-dialog` sizing rule (matching `.gold-add-modal-dialog` responsive width and mobile vertical scroll) in `static/finance-status.css`
- [X] T003 [P] Add reusable `setupModalDialog({ modal, openBtn, closeBtn, cancelBtn, onOpen, onReset })` helper in `static/finance-status.js` supporting open, Close (`×`), Cancel, backdrop click, `Escape` key (when `confirmModal` is hidden), and form/banner reset

**Checkpoint**: Shared modal styling and lifecycle helper ready.

---

## Phase 3: User Story 1 - Config Mapping "Add Asset Class / Type" Modal (Priority: P1) 🎯 MVP

**Goal**: Move the inline "Add Asset Class / Type (One-to-Many)" form on `#tab-config` into `#config-add-modal` triggered by `#config-open-add-modal-btn`.

- [X] T004 [P] [US1] Remove the inline `#config-add-form` section from `#tab-config`, add `<button id="config-open-add-modal-btn" class="btn btn-primary" type="button">+ Add Asset Class / Type</button>` to `#tab-config .toolbar-actions`, and add `#config-add-modal` (with `#config-add-close-btn`, `#config-modal-banner`, `#config-add-form`, `#config-add-cancel-btn`, and `#config-add-submit`) in `static/finance-status.html`
- [X] T005 [US1] Wire `#config-add-modal` via `setupModalDialog(...)` in `static/finance-status.js`, route validation/API errors to `#config-modal-banner`, reset `#config-asset-name` and `#config-fund-checkboxes` on open/close/success, and close the modal + show success banner on `#config-status-banner` + refresh `loadConfigMappings()`, `loadMappings()`, and `loadLookups()` on `POST /api/v1/financial-status/mappings` success

---

## Phase 4: User Story 2 - Finance Summary Updater "Add New Record" Modal (Priority: P1)

**Goal**: Move the inline "Add New Record" form on `#tab-add` into `#updater-add-modal` triggered by `#updater-open-add-modal-btn`.

- [X] T006 [P] [US2] Remove the inline `#updater-add-form` section from `#tab-add`, add `<button id="updater-open-add-modal-btn" class="btn btn-primary" type="button">+ Add New Record</button>` to `#tab-add .toolbar-actions`, and add `#updater-add-modal` (with `#updater-add-close-btn`, `#updater-modal-banner`, `#updater-add-empty-msg`, `#updater-add-form`, `#updater-add-cancel-btn`, and `#updater-add-submit`) in `static/finance-status.html`
- [X] T007 [US2] Wire `#updater-add-modal` via `setupModalDialog(...)` in `static/finance-status.js`, route validation/API errors to `#updater-modal-banner`, reset `#updater-add-status` and modal banner on open/close/success, keep `requestConfirmation(...)` layered above `#updater-add-modal`, and close the modal + show success banner on `#add-status-banner` + refresh `loadUpdaterRecords()` and `loadSummary()` on `POST /api/v1/financial-status` success

---

## Phase 5: User Story 3 - Shared Modal Consistency & Verification (Priority: P1)

**Goal**: Ensure `#gold-add-modal` also uses `setupModalDialog(...)` cleanly, verify `clearBanner` / `setBanner` safety, and update automated UI tests.

- [X] T008 [US3] Refactor `#gold-add-modal` in `static/finance-status.js` to use `setupModalDialog(...)` so all three creation modals share a single tested dismissal/reset code path
- [X] T009 [US3] Add UI assertions in `tests/test_finance_status_ui.py` verifying `#updater-open-add-modal-btn`, `#updater-add-modal`, `#config-open-add-modal-btn`, `#config-add-modal`, Close/Cancel controls, and `setupModalDialog` wiring

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T010 Run quickstart validation commands (`tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_finance_status_theme_toggle_consistency`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_creation_modals_for_updater_and_config`, `tests.test_finance_auth`, `tests.test_gold_purchase`) and verify all pass
