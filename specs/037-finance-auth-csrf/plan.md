# Implementation Plan: Finance Status Tracker Authentication & CSRF Protection

**Branch**: `037-finance-auth-csrf` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/037-finance-auth-csrf/spec.md)

**Input**: Feature specification from `/specs/037-finance-auth-csrf/spec.md`

## Summary

Add session-based authentication (`Flask-Login`) and CSRF protection (`Flask-WTF`) exclusively for the Finance Status Tracker (`/finance-status`, `/api/v1/financial-status*`, `/api/v1/prompts*`) while keeping `/` and all non-finance routes completely public. Add `/login` (`GET`, `POST`) and `/logout` (`POST`) validated against `FINANCE_USER` and `FINANCE_PASS_HASH` (`werkzeug.security.check_password_hash`), configure secure cookies (`HttpOnly`, `SameSite=Lax`, env `SECRET_KEY`), attach `X-CSRFToken` to all Finance frontend `fetch()` mutations, add a Logout button in the Finance header, and amend `.specify/memory/constitution.md` with the mandatory Access-Control Classification Check (`Login Required: Yes/No`).

## Technical Context

**Language/Version**: Python 3.x + Vanilla HTML5/CSS3/JS

**Primary Dependencies**: `Flask`, `Flask-Login`, `Flask-WTF`, `Werkzeug`

**Storage**: Signed HTTP session cookies (no new DB tables)

**Testing**: `python -m unittest` (`tests/test_finance_auth.py`, `tests/test_finance_status_ui.py`, `tests/test_financial_status.py`, `tests/test_prompts.py`, `tests/test_alerts.py`)

**Target Platform**: Android/Termux (`phone-dashboard`) and desktop/mobile browsers

**Project Type**: Modular Flask web app with vanilla static frontend

**Constraints**: Non-finance routes (`/`, `/api/alerts`, `/api/system`, `/api/wifi`, `/api/torrents`, `/api/telegram/*`) must remain 100% public without login or Finance CSRF requirements.

## Constitution Check

- **I. Modular Blueprint Architecture**: PASS — `modules/auth.py` encapsulates auth blueprint & `init_auth(app)`.
- **II. Lightweight Vanilla Frontend**: PASS — `/login` and Finance header Logout use plain HTML/CSS/JS.
- **IV. Minimalist Dependency Policy**: JUSTIFIED EXCEPTION — `Flask-Login` and `Flask-WTF` are explicitly mandated by this feature specification for standard session auth and CSRF protection.
- **VI. Documentation Synchronization**: PASS — `docs/features.md`, `docs/api.md`, and `.specify/memory/constitution.md` updated in the same change.
- **XI. Dashboard Access-Control Classification Check (new)**: PASS — Spec declares `Login Required: Yes` for Finance Status Tracker and `Login Required: No` for Core Patoli MotoHub Dashboard.

## Project Structure

```text
.specify/memory/constitution.md   # Add Principle XI (Dashboard Access-Control Classification Check, v1.6.0)
app.py                            # Call init_auth(app) & exempt non-finance blueprints from CSRFProtect
modules/
├── auth.py                       # NEW: .env loader, LoginManager, CSRFProtect, /login, /logout
├── finance_status_ui.py          # Protect /finance-status with @login_required & inject csrf_token
├── financial_status.py           # Enforce @login_required on all /api/v1/financial-status routes
└── prompts.py                    # Enforce @login_required on all /api/v1/prompts routes
static/
├── login.html                    # NEW: Mobile-friendly login page matching Patoli MotoHub aesthetic
├── finance-status.html           # Add <meta name="csrf-token"> and header Logout form button
├── finance-status.css            # Style header actions / Logout button cleanly
└── finance-status.js             # Add X-CSRFToken header & 401 redirect handling in fetch() calls
tests/
├── test_finance_auth.py          # NEW: Auth, 401 JSON, CSRF 400, login/logout, public route tests
├── test_finance_status_ui.py     # Authenticate test client for Finance UI tests
├── test_financial_status.py      # Authenticate test client for Finance API tests
└── test_prompts.py               # Authenticate test client for Prompts API tests
docs/
├── features.md                   # Document Finance auth, CSRF, /login, /logout
└── api.md                        # Document FINANCE_USER, FINANCE_PASS_HASH, SECRET_KEY
```

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| Adding `Flask-Login` and `Flask-WTF` (Principle IV) | Explicitly requested by user spec for session management and CSRF protection | Hand-rolled session/CSRF tokens are error-prone and violate explicit spec requirements |
