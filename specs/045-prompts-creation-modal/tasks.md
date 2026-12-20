---

description: "Task list for Prompts Section Creation Modal"
---

# Tasks: Prompts Section Creation Modal

**Input**: Design documents from `/specs/045-prompts-creation-modal/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/prompts-creation-modal-ui.md`, `quickstart.md`

**Tests**: Included in `tests/test_finance_status_ui.py` to verify the Prompts modal button, dialog, dismissal controls, and JS wiring.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`)
- Include exact file paths in descriptions

## Phase 1: Setup & Baseline

- [X] T001 Verify existing Finance Status UI & Prompts API baseline tests in `tests/test_finance_status_ui.py` and `tests/test_prompts.py`

---

## Phase 2: User Story 1 & 2 - Add New Prompt Modal, Dismissal, Reset & Banner Safety (Priority: P1) 🎯 MVP

**Goal**: Move the inline `#prompts-add-form` out of `#tab-prompts` into `#prompts-add-modal` triggered by `#prompts-open-add-modal-btn`, wired via `setupModalDialog(...)` with Close (`×`), Cancel, Escape, backdrop click, form/banner reset, and post-save refresh.

- [X] T002 [P] [US1] Remove the inline `#prompts-add-form` section from `#tab-prompts`, add `<button id="prompts-open-add-modal-btn" class="btn btn-primary" type="button">+ Add New Prompt</button>` to `#tab-prompts .toolbar-actions`, and add `#prompts-add-modal` (using `.modal-backdrop` / `.modal-dialog.card.creation-modal-dialog` with `#prompts-add-close-btn`, `#prompts-modal-banner`, `#prompts-add-form`, `#prompts-add-cancel-btn`, and `#prompts-add-submit`) in `static/finance-status.html`
- [X] T003 [US1] Wire `#prompts-add-modal` via `setupModalDialog(...)` in `static/finance-status.js`, route validation/API errors to `#prompts-modal-banner`, reset `#prompts-add-title`, `#prompts-add-text`, and `#prompts-modal-banner` on open/close/success via `clearBanner`, keep `requestConfirmation(...)` layered above `#prompts-add-modal`, and close the modal + show success banner on `#prompts-status-banner` + call `loadPrompts()` on `POST /api/v1/prompts` success
- [X] T004 [US2] Add `test_prompts_creation_modal_and_controls` in `tests/test_finance_status_ui.py` verifying `#prompts-open-add-modal-btn`, `#prompts-add-modal` (with Close/Cancel/banner/form), absence of `#prompts-add-form` inside `#tab-prompts`, and `promptsModalCtrl = setupModalDialog(` in `static/finance-status.js`

---

## Phase 3: Polish & Cross-Cutting Concerns

- [X] T005 Run quickstart validation commands (`tests.test_finance_status_ui.TestFinanceStatusUI.test_prompts_creation_modal_and_controls`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_creation_modals_for_updater_and_config`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_gold_purchase_tab_position_and_controls`, `tests.test_finance_status_ui.TestFinanceStatusUI.test_finance_status_theme_toggle_consistency`, `tests.test_prompts`, `tests.test_finance_auth`) and verify all pass
