# Implementation Plan: Sort All Columns in Finance Tables

**Branch**: `013-finance-table-all-sorting` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/013-finance-table-all-sorting/spec.md)

**Input**: Feature specification from `/specs/013-finance-table-all-sorting/spec.md`

## Summary

Enable sorting on all columns (including `Type of Fund` and `Asset Class / Type`) in both **Fund-Type Progress** and **Asset Class Breakdown** by adding `sortable` attributes to the remaining text `<th>` headers in `static/finance-status.html` and updating `sortRows()` + click handlers in `static/finance-status.js`.

## Technical Context

**Language/Version**: HTML5 / Vanilla ES6 JavaScript  
**Primary Dependencies**: None  
**Testing**: `unittest` (`tests/test_finance_status_ui.py`) + browser verification  
**Target Platform**: Mobile & Desktop browsers  
**Project Type**: Vanilla SPA (`static/finance-status.{html,js}`)  
**Constraints**: Zero external dependencies; update `docs/features.md` per Constitution Principle VI  

## Constitution Check

- **I–V**: PASS — Minimal, local update reusing `sortRows()`.
- **VI. Documentation Synchronization**: PASS — `docs/features.md` updated.

## Project Structure

```text
static/
├── finance-status.html         # Add sortable attributes to Type of Fund & Asset Class / Type headers
└── finance-status.js           # Extend sortRows() for case-insensitive strings & default asc for text
tests/
└── test_finance_status_ui.py   # Assert new data-sort attributes
docs/
└── features.md                 # Document sorting across all columns
```

## Complexity Tracking

No constitution violations; no complexity exceptions required.
