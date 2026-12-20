# Implementation Plan: Dual Authentication for Finance Status Tracker APIs

**Branch**: `038-finance-api-bearer-auth` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/038-finance-api-bearer-auth/spec.md)

**Input**: Feature specification from `/specs/038-finance-api-bearer-auth/spec.md`

## Summary

Implement a reusable `@finance_auth_required` decorator in `modules/auth.py` supporting Path A (constant-time `FINANCE_API_TOKEN` Bearer auth), Path B (Flask-Login session + `validate_csrf` on mutations), and Path C (`401` JSON rejection), apply it exclusively to all routes in `modules/financial_status.py` and `modules/prompts.py`, exempt those API blueprints from Flask-WTF's global CSRF hook so Bearer calls aren't blocked before `@finance_auth_required`, keep `/finance-status` browser-session-only and `/` + non-finance routes public, and document `FINANCE_API_TOKEN` in `.env.example` and `docs/`.

## Technical Context

**Language/Version**: Python 3.x (`Flask`, `Flask-Login`, `Flask-WTF`, `hmac`)

**Primary Dependencies**: `Flask`, `Flask-Login`, `Flask-WTF`, `Werkzeug`

**Storage**: Environment variables (`.env`) + HTTP session cookies

**Testing**: `python -m unittest` (`tests/test_finance_auth.py`, `tests/test_prompts.py`, `tests/test_alerts.py`, `tests/test_system_info.py`)

**Target Platform**: Android/Termux (`phone-dashboard`) and local dev

**Project Type**: Modular Flask web application

**Constraints**: No hardcoded tokens; `@finance_auth_required` exclusively on Finance APIs; UI routes remain `@login_required` only; non-finance routes remain public.

## Constitution Check

- **I. Modular Blueprint Architecture**: PASS — auth logic lives in `modules/auth.py`.
- **II. Lightweight Vanilla Frontend**: PASS — no frontend changes needed.
- **III–V. Resilience, Minimalism, Simplicity**: PASS — uses stdlib `hmac.compare_digest` and existing `Flask-WTF` `validate_csrf`.
- **VI. Documentation Synchronization**: PASS — updates `.env.example`, `docs/api.md`, and `docs/features.md`.
- **XI. Dashboard Access-Control Classification Check**: PASS — Finance APIs (`Login Required: Yes`, Bearer or Session+CSRF), Finance UI (`Login Required: Yes`, Session only), Core Dashboard (`Login Required: No`).

## Project Structure

```text
.env.example                      # NEW: Document FINANCE_API_TOKEN, FINANCE_USER, FINANCE_PASS_HASH, SECRET_KEY
modules/
├── auth.py                       # Add finance_auth_required decorator & exempt Finance API blueprints from global CSRFProtect
├── financial_status.py           # Apply @finance_auth_required to all endpoints
└── prompts.py                    # Apply @finance_auth_required to all endpoints
tests/
└── test_finance_auth.py          # Add Path A Bearer, Path B Session+CSRF, Path C 401, and UI/public isolation tests
docs/
├── api.md                        # Document FINANCE_API_TOKEN and Bearer auth
└── features.md                   # Document dual auth for Finance APIs
```

## Complexity Tracking

No constitution violations.
