# Implementation Plan: Gold Purchase Tab in Finance Status Tracker

**Branch**: `041-gold-purchase-tab` | **Date**: 2026-12-20 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/041-gold-purchase-tab/spec.md)

**Input**: Feature specification from `/specs/041-gold-purchase-tab/spec.md`

## Summary

Add a **Gold Purchase** tab immediately after **Summary** in the Finance Status Tracker (`/finance-status`) backed by a new `modules/gold_purchase.py` Flask Blueprint (`/api/v1/gold-purchase/*`) secured with `@finance_auth_required`, featuring a Scheme Summary card with single-button inline Edit/Save/Cancel and a Gold Purchase Details CRUD table with 7 columns, `Amount / Rate` weight auto-calculation (with manual override), status badges, and Confirm/Cancel confirmation popups on all mutations.

## Technical Context

**Language/Version**: Python 3.x (Flask + `psycopg`) + Vanilla HTML5/CSS3/JS

**Primary Dependencies**: `Flask`, `Flask-Login`, `Flask-WTF`, `psycopg`

**Storage**: PostgreSQL (`gold_scheme_summary`, `gold_purchase_entries`)

**Testing**: `python -m unittest` (`tests/test_gold_purchase.py`, `tests/test_finance_status_ui.py`, `tests/test_finance_auth.py`)

**Target Platform**: Android/Termux (`phone-dashboard`) and desktop/mobile browsers

**Constraints**: Must enforce `@login_required` on UI, `@finance_auth_required` on `/api/v1/gold-purchase/*`, confirmation popups on all mutations, Light/Dark Mode parity, and `/api/v1/` documentation in `docs/api.md`.

## Constitution Check

- **I–V. Modularity, Vanilla Frontend, Resilience, Minimalism, Simplicity**: PASS — standalone `modules/gold_purchase.py` blueprint + vanilla SPA tab.
- **VI & XIII. Documentation & API Versioning**: PASS — `/api/v1/gold-purchase/*` documented in `docs/api.md` (`Secured`) and `docs/features.md`.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: PASS — Scheme Save, Add, Update, and Delete all use `openConfirmModal()`.
- **XI. Dashboard Access-Control Classification Check**: PASS — Protected (`Login Required: Yes`) via `@finance_auth_required`.

## Project Structure

```text
modules/
└── gold_purchase.py              # NEW: /api/v1/gold-purchase/* Blueprint (scheme + entries CRUD, @finance_auth_required)
static/
├── finance-status.html           # Add Gold Purchase tab button after Summary & #tab-gold panel
├── finance-status.css            # Add status badge & inline Scheme Summary edit styles
└── finance-status.js             # Add Gold Purchase loader, Scheme inline edit, Purchase CRUD, weight auto-calc
tests/
├── test_gold_purchase.py         # NEW: Auth, CSRF, Bearer, scheme CRUD, entries CRUD, weight calc tests
└── test_finance_status_ui.py     # Assert Gold Purchase tab order & elements
docs/
├── api.md                        # Add all 6 /api/v1/gold-purchase/* endpoints to inventory table
└── features.md                   # Document Gold Purchase tab under Finance Status Tracker
```

## Complexity Tracking

No constitution violations.
