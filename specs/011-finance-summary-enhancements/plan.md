# Implementation Plan: Finance Summary Layout, Totals & Sorting

**Branch**: `011-finance-summary-enhancements` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/011-finance-summary-enhancements/spec.md)

**Input**: Feature specification from `/specs/011-finance-summary-enhancements/spec.md`

## Summary

Enhance the `/finance-status` **Index / Summary** view in `static/finance-status.{html,css,js}` to: (1) move `.charts-row` above **Fund-Type Progress**, (2) bound Chart 2's timeline to `<= state.selectedMonth`, (3) add a pinned `<tfoot>` **Total** row to **Fund-Type Progress**, and (4) add descending/ascending click sorting on `Current Status`, `Previous Month`, and `Monthly Progress (Δ)` headers in both **Fund-Type Progress** and **Asset Class Breakdown**.

## Technical Context

**Language/Version**: HTML5 / Vanilla CSS / Vanilla ES6 JavaScript  
**Primary Dependencies**: None  
**Testing**: `unittest` (`tests/test_finance_status_ui.py`) + browser verification  
**Target Platform**: Mobile & Desktop browsers  
**Project Type**: Vanilla SPA (`static/finance-status.{html,css,js}`)  
**Constraints**: Zero external dependencies; update `docs/features.md` per Constitution Principle VI  

## Constitution Check

- **I–V**: PASS — Purely local vanilla SPA enhancements in `static/`.
- **VI. Documentation Synchronization**: PASS — `docs/features.md` updated.

## Project Structure

```text
static/
├── finance-status.html         # Move .charts-row above Fund-Type Progress; add <tfoot> & sortable headers
├── finance-status.css          # Add tfoot total row & sortable header indicator styles
└── finance-status.js           # Bound Chart 2 to selectedMonth, compute Total row, add table sorting
tests/
└── test_finance_status_ui.py   # Assert fund-summary-foot & sortable headers
docs/
└── features.md                 # Document updated layout, Total row, period-bounded Chart 2, & sorting
```

## Complexity Tracking

No constitution violations; no complexity exceptions required.
