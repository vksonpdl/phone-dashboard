---

description: "Task list for Dual Authentication for Finance Status Tracker APIs"
---

# Tasks: Dual Authentication for Finance Status Tracker APIs

**Input**: Design documents from `/specs/038-finance-api-bearer-auth/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/038-finance-api-bearer-auth/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/038-finance-api-bearer-auth/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/038-finance-api-bearer-auth/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/038-finance-api-bearer-auth/data-model.md), [finance-api-dual-auth.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/038-finance-api-bearer-auth/contracts/finance-api-dual-auth.md)

**Tests**: Unit and integration tests in `tests/test_finance_auth.py`.

**Organization**: Tasks are grouped by user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 & 2 - Implement `@finance_auth_required` & Apply to Secured Finance APIs (Priority: P1) 🎯 MVP

**Goal**: Implement `@finance_auth_required` with Path A (Bearer `FINANCE_API_TOKEN` via `hmac.compare_digest`), Path B (Flask-Login session + `validate_csrf` on mutations returning `400` JSON), and Path C (`401` JSON), apply it exclusively to Finance APIs, and exempt Finance API blueprints from global CSRFProtect so Bearer requests aren't blocked early.

**Independent Test**: Verify Bearer token works on `GET`/`POST`/`PUT`/`PATCH`/`DELETE` without cookies/CSRF, invalid Bearer returns `401` JSON, browser session + `X-CSRFToken` works, missing `X-CSRFToken` returns `400` JSON, `/finance-status` ignores Bearer tokens, and `/` + non-finance routes stay public.

### Implementation

- [X] T001 [US1] Implement `finance_auth_required` decorator (Path A Bearer `FINANCE_API_TOKEN` via `hmac.compare_digest`, Path B `current_user.is_authenticated` + `validate_csrf` returning `400` JSON on `POST`/`PUT`/`PATCH`/`DELETE`, Path C `401` JSON) and exempt `financial_status` and `prompts` blueprints from global `CSRFProtect` in `modules/auth.py`
- [X] T002 [P] [US1] Replace `@bp.before_request @login_required` with `@finance_auth_required` on all endpoints in `modules/financial_status.py`
- [X] T003 [P] [US1] Replace `@bp.before_request @login_required` with `@finance_auth_required` on all endpoints in `modules/prompts.py`
- [X] T004 [US2] Expand `tests/test_finance_auth.py` to test Path A (valid Bearer `GET`/`POST`/`PUT`/`DELETE`, invalid/malformed Bearer `401` JSON, empty `FINANCE_API_TOKEN` `401` JSON, Bearer on `/finance-status` still redirects to `/login`), Path B (session + `X-CSRFToken` succeeds, missing/invalid `X-CSRFToken` returns `400` JSON), Path C (`401` JSON), and public route isolation

**Checkpoint**: Dual authentication works for both Postman/scripts and browser sessions without affecting `/finance-status` UI gating or public routes

---

## Phase 2: Polish & Cross-Cutting Concerns

**Purpose**: Environment template, documentation synchronization, and final verification

- [X] T005 [P] Create `.env.example` documenting `FINANCE_API_TOKEN`, `FINANCE_USER`, `FINANCE_PASS_HASH`, `SECRET_KEY`, and existing optional env vars with placeholder values only
- [X] T006 [P] Update `docs/api.md` and `docs/features.md` to document `FINANCE_API_TOKEN` (`Authorization: Bearer <FINANCE_API_TOKEN>`) for Finance APIs
- [X] T007 Run `python -m unittest tests.test_finance_auth tests.test_prompts tests.test_alerts tests.test_system_info -v` and verify all tests pass

---

## Dependencies & Execution Order

- `T001` must complete before `T002`, `T003`, and `T004`.
- `T002` and `T003` can run in parallel.
- `T005` and `T006` can run in parallel at any time.
- `T007` runs last.
