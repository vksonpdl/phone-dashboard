---

description: "Task list for Finance Status Tracker Authentication & CSRF Protection"
---

# Tasks: Finance Status Tracker Authentication & CSRF Protection

**Input**: Design documents from `/specs/037-finance-auth-csrf/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/037-finance-auth-csrf/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/037-finance-auth-csrf/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/037-finance-auth-csrf/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/037-finance-auth-csrf/data-model.md), [auth-finance.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/037-finance-auth-csrf/contracts/auth-finance.md)

**Tests**: Unit and integration tests in `tests/test_finance_auth.py` and updated Finance test suites.

**Organization**: Tasks are grouped by phase and user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Foundational Authentication Infrastructure

**Purpose**: Install `Flask-Login` and `Flask-WTF` and implement core session/CSRF/login infrastructure

- [X] T001 Install `Flask-Login` and `Flask-WTF` in the active Python environment and verify imports
- [X] T002 Create `modules/auth.py` with `.env` loader, `FinanceUser(UserMixin)`, `LoginManager` (JSON `401` for `/api/*`, `/login?next=...` redirect for UI), `CSRFProtect`, `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE="Lax"`, env `SECRET_KEY`, `/login` (`GET`, `POST` using `FINANCE_USER` and `FINANCE_PASS_HASH` + `check_password_hash`), and `/logout` (`POST` redirecting to `/`)
- [X] T003 [P] Create mobile-friendly `static/login.html` matching Patoli MotoHub styling with `csrf_token`, error message display, safe `next` handling, and a link back to `/`

---

## Phase 2: User Stories 1 & 2 - Public Core Dashboard + Protected Finance UI & APIs (Priority: P1) 🎯 MVP

**Goal**: Keep `/` and all non-finance routes public while enforcing `@login_required` and CSRF protection across Finance Status Tracker UI and APIs.

**Independent Test**: Verify `/` and `/api/alerts` work without login, `/finance-status` redirects to `/login?next=/finance-status`, Finance APIs return `401` JSON when logged out and `400` without `X-CSRFToken`, and `/logout` returns to `/` and re-locks Finance routes.

### Implementation

- [X] T004 [US1] Register `init_auth(app)` in `app.py` and exempt non-finance blueprints from `CSRFProtect` so `/` and all non-finance endpoints remain public without login or Finance CSRF tokens
- [X] T005 [P] [US2] Protect `/finance-status` with `@login_required` and render `static/finance-status.html` with `csrf_token()` in `modules/finance_status_ui.py`
- [X] T006 [P] [US2] Enforce `@login_required` on all endpoints in `modules/financial_status.py` and `modules/prompts.py`
- [X] T007 [US2] Add `<meta name="csrf-token" content="{{ csrf_token() }}">` and header `POST /logout` form button in `static/finance-status.html`, style header actions in `static/finance-status.css`, and send `X-CSRFToken` + handle `401` redirects in `static/finance-status.js`
- [X] T008 [US2] Create `tests/test_finance_auth.py` testing public `/` & `/api/alerts`, `/finance-status` redirect, `401` JSON on Finance APIs, `400` on missing `X-CSRFToken`, valid login + `?next=` redirect, and `/logout`; update `tests/test_finance_status_ui.py`, `tests/test_financial_status.py`, and `tests/test_prompts.py` to authenticate test clients

**Checkpoint**: Core dashboard is public and Finance Status Tracker UI + APIs are fully protected

---

## Phase 3: User Story 3 - Constitution Access-Control Classification Rule (Priority: P2)

**Goal**: Require every new dashboard, sub-dashboard, or module specification to declare `Login Required: Yes/No` upfront.

**Independent Test**: Inspect `.specify/memory/constitution.md` for Principle XI (**Dashboard Access-Control Classification Check**).

### Implementation

- [X] T009 [P] [US3] Amend `.specify/memory/constitution.md` (`1.5.0` to `1.6.0`) to add Principle XI (**Dashboard Access-Control Classification Check**)

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and full test verification

- [X] T010 [P] Update `docs/features.md` and `docs/api.md` to document Finance authentication (`/login`, `/logout`), CSRF `X-CSRFToken` header, and `FINANCE_USER`, `FINANCE_PASS_HASH`, `SECRET_KEY` environment variables
- [X] T011 Run `python -m unittest tests.test_finance_auth tests.test_finance_status_ui tests.test_financial_status tests.test_prompts tests.test_alerts tests.test_system_info -v` and verify all tests pass

---

## Dependencies & Execution Order

- `T001` must finish before `T002` and `T004`.
- `T003` can run in parallel with `T002`.
- `T004`, `T005`, `T006`, `T007` follow `T002`; `T005` and `T006` can run in parallel.
- `T008` follows `T004`–`T007`.
- `T009` and `T010` can run in parallel at any time.
- `T011` runs last.
