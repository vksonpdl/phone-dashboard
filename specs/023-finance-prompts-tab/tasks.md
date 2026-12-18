---

description: "Task list for Finance Tracker Reusable Prompts Tab implementation"
---

# Tasks: Finance Tracker Reusable Prompts Tab

**Input**: Design documents from `/specs/023-finance-prompts-tab/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/prompts-api-ui.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Persist & Manage Prompts via CRUD API (Priority: P1) 🎯 MVP

**Goal**: Provide PostgreSQL `prompts` table and validated `/api/v1/prompts` CRUD endpoints (`GET`, `POST`, `PUT`/`PATCH`, `DELETE`) with unique `title` enforcement on insert and update

**Independent Test**: `GET /api/v1/prompts`, `POST /api/v1/prompts`, `PUT`/`PATCH /api/v1/prompts/<id>`, and `DELETE /api/v1/prompts/<id>` succeed for valid multi-line prompts and return `400` on empty fields or `409` on duplicate titles

- [X] T001 [US1] Create `modules/prompts.py` Blueprint (`/api/v1/prompts`) with lazy `prompts` table (`id`, unique non-null `title`, `prompt_text TEXT`, `created_at`, `updated_at`), `GET`, `POST`, `PUT`/`PATCH`, and `DELETE` endpoints, non-empty validation, and `409 Conflict` duplicate-title handling on insert and update
- [X] T002 [P] [US1] Add unit tests in `tests/test_prompts.py` covering `GET`, `POST`, `PUT`/`PATCH`, `DELETE`, empty-field `400`, duplicate-title `409` on insert & update, `404`, and `503`

---

## Phase 2: User Story 2 - View & Copy Formatted Prompts in the "Prompts" Tab (Priority: P2)

**Goal**: Add the **Prompts** tab to `/finance-status` matching Dark/Light mode and Print/Refresh toolbar layout, rendering multi-line prompts with preserved newlines/bullets and a **Copy** button

**Independent Test**: Opening **Prompts** fetches `/api/v1/prompts`, renders multi-line prompts with `white-space: pre-wrap`, respects Dark/Light mode, and copies prompt text via **Copy**

- [X] T003 [US2] Add `#tab-btn-prompts` (`Prompts`) and `#tab-prompts` panel (with `#print-prompts-btn` left of `#prompts-refresh-btn`, `#prompts-status-banner`, `#prompts-add-form`, and `#prompts-list`) in `static/finance-status.html`
- [X] T004 [P] [US2] Add theme-aware CSS for `.prompt-card`, `.prompt-header`, `.prompt-body` (`white-space: pre-wrap`), `.prompt-textarea`, and `@media print` exclusions in `static/finance-status.css`
- [X] T005 [US2] Implement `loadPrompts()`, `renderPrompts()`, and **Copy** button handler in `static/finance-status.js`, and wire `#prompts-refresh-btn` and `.btn-print`

---

## Phase 3: User Story 3 - Insert, Update & Delete Prompts with Confirmation Popups (Priority: P3)

**Goal**: Support multi-line `<textarea>` Insert, inline Edit/Save (Update), and Delete in **Prompts**, each guarded by **Confirm** / **Cancel** confirmation popups

**Independent Test**: Triggering Insert, Edit Save, or Delete opens `#updater-confirm-modal`; **Cancel** aborts without changes while **Confirm** executes the API call and refreshes `#prompts-list`

- [X] T006 [US3] Implement `<textarea>` Insert (`#prompts-add-form`), inline Edit/Save (`PUT /api/v1/prompts/<id>`), and Delete (`DELETE /api/v1/prompts/<id>`) handlers in `static/finance-status.js` guarded by `requestConfirmation()` popups

---

## Phase 4: Polish & Documentation Synchronization

**Purpose**: Update UI tests, synchronize documentation per Constitution Principle VI, and validate

- [X] T007 [P] Update `tests/test_finance_status_ui.py` to assert `"Prompts"`, `tab-prompts`, `print-prompts-btn`, `prompts-add-form`, `prompts-add-title`, `prompts-add-text`, and `prompts-list`
- [X] T008 [P] Update `docs/api.md`, `docs/features.md`, `docs/contributing.md`, and `README.md` to document `/api/v1/prompts`, `modules/prompts.py`, and the **Prompts** tab
- [ ] T009 Run `python -m unittest discover -s tests` and validate against `specs/023-finance-prompts-tab/quickstart.md`
