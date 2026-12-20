---

description: "Task list for Gold Purchase Tab in Finance Status Tracker"
---

# Tasks: Gold Purchase Tab in Finance Status Tracker

**Input**: Design documents from `/specs/041-gold-purchase-tab/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/041-gold-purchase-tab/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/041-gold-purchase-tab/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/041-gold-purchase-tab/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/041-gold-purchase-tab/data-model.md), [gold-purchase-api.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/041-gold-purchase-tab/contracts/gold-purchase-api.md)

**Tests**: Unit and integration tests in `tests/test_gold_purchase.py` and `tests/test_finance_status_ui.py`.

**Organization**: Tasks are grouped by user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1, 2 & 3 - Secured Backend APIs (`modules/gold_purchase.py`) (Priority: P1) 🎯 MVP

**Goal**: Implement the PostgreSQL-backed `/api/v1/gold-purchase/*` blueprint secured by `@finance_auth_required` supporting Scheme Summary (`GET`, `PUT`) and Gold Purchase Entries (`GET`, `POST`, `PUT`, `DELETE`).

**Independent Test**: Verify `401` JSON when logged out, Bearer token & Session+CSRF auth, `GET`/`PUT` scheme summary, and `POST`/`GET`/`PUT`/`DELETE` purchase entries including `Amount / Rate` weight calculation and enum validation.

### Implementation

- [X] T001 [US1] Create `modules/gold_purchase.py` with `bp = Blueprint("gold_purchase", __name__, url_prefix="/api/v1/gold-purchase")`, `@bp.before_request @finance_auth_required`, lazy schema creation (`gold_scheme_summary`, `gold_purchase_entries`), and `GET`/`PUT /scheme` + `GET`/`POST /entries` + `PUT`/`DELETE /entries/<id>` endpoints
- [X] T002 [P] [US1] Create `tests/test_gold_purchase.py` covering `@finance_auth_required` (`401` JSON, Bearer token, Session+CSRF `400`/`200`), Scheme Summary `GET`/`PUT`, and Purchase Entries CRUD, weight calculation, and validation

---

## Phase 2: User Story 1, 2 & 3 - Gold Purchase Tab UI (`static/finance-status.*`) (Priority: P1)

**Goal**: Add the **Gold Purchase** tab immediately after **Summary**, implement Scheme Summary single-button inline Edit/Save/Cancel, and implement Gold Purchase Details CRUD with auto-calculated `Weight (g)`, status badges, and Confirm/Cancel confirmation popups on every mutation.

**Independent Test**: Load `/finance-status`, verify **Gold Purchase** tab order, inline edit Scheme Summary with confirmation popup, and Add/Update/Delete Gold Purchase rows with `Amount / Rate` auto-calculation and confirmation popups.

### Implementation

- [X] T003 [P] [US1] Add the `Gold Purchase` tab button immediately after `Summary` and add `<section id="tab-gold" class="tab-panel">` (Scheme Summary card with single `Edit` button + `Save`/`Cancel`, Add Gold Purchase form, and Gold Purchase Details 7-column table) in `static/finance-status.html`
- [X] T004 [P] [US2] Add styling for Scheme Summary inline grid, compact Edit/Save/Cancel controls, and Payment Status badges (`Confirmed`, `Pending`, `In-Progress`) in `static/finance-status.css`
- [X] T005 [US3] Implement Gold Purchase tab loading, Scheme Summary inline edit/save/cancel (with `openConfirmModal`), Purchase Add/Edit/Delete CRUD (with `openConfirmModal`), and `Purchase Amount / Gold Rate` weight auto-calculation with manual override in `static/finance-status.js`
- [X] T006 [P] [US1] Update `tests/test_finance_status_ui.py` to assert `Gold Purchase` appears immediately after `Summary` and contains Scheme Summary and Gold Purchase Details controls

---

## Phase 3: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and full verification

- [X] T007 [P] Document all 6 `/api/v1/gold-purchase/*` endpoints (`Secured`) in `docs/api.md` and the **Gold Purchase** tab in `docs/features.md`
- [X] T008 Run `python -m unittest tests.test_gold_purchase tests.test_finance_auth tests.test_prompts tests.test_alerts tests.test_system_info -v` and verify all tests pass

---

## Dependencies & Execution Order

- `T001` and `T003`, `T004`, `T007` can run in parallel.
- `T002` follows `T001`.
- `T005` follows `T003`.
- `T006` follows `T003`.
- `T008` runs last.
