# Implementation Plan: Shared Dashboard Navigation Bar & Governance Rules

**Branch**: `039-shared-dashboard-nav-rules` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/039-shared-dashboard-nav-rules/spec.md)

**Input**: Feature specification from `/specs/039-shared-dashboard-nav-rules/spec.md`

## Summary

Add a lightweight, responsive shared top navigation bar (`<nav class="global-nav">`) via `static/shared-nav.css` to both `static/index.html` (`/`) and `static/finance-status.html` (`/finance-status`) with active state highlighting and Light/Dark Mode support, preserving existing auth redirects and Finance Logout placement; and amend `.specify/memory/constitution.md` (`1.6.0` -> `1.7.0`) to enforce Shared Navigation Bar Inclusion and Telegram Device Info URL Registration for all future dashboards.

## Technical Context

**Language/Version**: Vanilla HTML5 / CSS3

**Primary Dependencies**: None

**Storage**: N/A

**Testing**: `python -m unittest` (`tests/test_alerts.py`, `tests/test_finance_auth.py`, `tests/test_system_info.py`)

**Target Platform**: Android/Termux (`phone-dashboard`) and desktop/mobile browsers

**Project Type**: Modular Flask web app with vanilla static frontend

**Constraints**: Must preserve public `/` access, `/login?next=/finance-status` redirect, and uncluttered Finance header Logout button.

## Constitution Check

- **I–V. Modularity, Vanilla Frontend, Minimalism, Simplicity**: PASS — single shared CSS file `static/shared-nav.css` + standard `<a>` links.
- **VI. Documentation Synchronization**: PASS — updates `.specify/memory/constitution.md` and `docs/features.md`.
- **XI. Dashboard Access-Control Classification Check**: PASS — preserves `/` (`Login Required: No`) and `/finance-status` (`Login Required: Yes`).

## Project Structure

```text
.specify/memory/constitution.md   # Add Principle XII (Shared Nav Inclusion & Telegram Device Info URL Registration, v1.7.0)
static/
├── shared-nav.css                # NEW: Shared responsive Light/Dark-aware top navigation bar styles
├── index.html                    # Link shared-nav.css and add <nav class="global-nav"> with Patoli MotoHub active
└── finance-status.html           # Link shared-nav.css and add <nav class="global-nav"> with Finance Status Tracker active
tests/
├── test_alerts.py                # Assert shared nav bar & links on /
└── test_finance_auth.py          # Assert shared nav bar & active link on /finance-status + redirect from /
docs/
└── features.md                   # Document shared top navigation bar across dashboards
```

## Complexity Tracking

No constitution violations.
