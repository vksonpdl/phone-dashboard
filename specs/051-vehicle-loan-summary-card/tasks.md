---

description: "Task list for Vehicle Loan Summary Card Layout"
---

# Tasks: Vehicle Loan Summary Card Layout

**Input**: Design documents from `/specs/051-vehicle-loan-summary-card/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/vehicle-loan-card-ui.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`)
- Include exact file paths in descriptions

## Phase 1: User Story 1 - Vehicle Loan Card/Grid Alignment (Priority: P1) 🎯 MVP

- [X] T001 [US1] Refactor `#tab-vehicle-loan` in `static/finance-status.html` to replace the raw `<table>` with `.card.gold-scheme-card`, `.gold-scheme-header`, `.gold-scheme-actions` (containing `#vehicle-loan-edit-btn`), and `.gold-scheme-grid` containing all 10 `.gold-scheme-field` items (preserving all `#vl-*` IDs and zero Delete controls)
- [X] T002 [P] [US1] Update `test_vehicle_loan_tab_and_gold_modal_defaults` in `tests/test_finance_status_ui.py` to assert `.gold-scheme-card`, `.gold-scheme-grid`, and absence of `<table` inside `#tab-vehicle-loan`

## Phase 2: Polish & Verification

- [X] T003 Run `tests.test_finance_status_ui` and `tests.test_vehicle_loan` and verify all pass
