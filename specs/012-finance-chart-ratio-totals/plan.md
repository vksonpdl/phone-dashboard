# Implementation Plan: Asset Class Total Row & 40:60 Chart Ratio

**Branch**: `012-finance-chart-ratio-totals` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/012-finance-chart-ratio-totals/spec.md)

**Input**: Feature specification from `/specs/012-finance-chart-ratio-totals/spec.md`

## Summary

Add a pinned `<tfoot>` **Total** row (`#line-items-foot`) to **Asset Class Breakdown** in `static/finance-status.{html,js}`, and update `.charts-row` in `static/finance-status.css` to a responsive `2fr 3fr` (40:60) ratio on desktop/tablet viewports.

## Technical Context

**Language/Version**: HTML5 / Vanilla CSS / Vanilla ES6 JavaScript  
**Primary Dependencies**: None  
**Testing**: `unittest` (`tests/test_finance_status_ui.py`) + browser verification  
**Target Platform**: Mobile & Desktop browsers  
**Project Type**: Vanilla SPA (`static/finance-status.{html,css,js}`)  
**Constraints**: Zero external dependencies; update `docs/features.md` per Constitution Principle VI  

## Constitution Check

- **I–V**: PASS — Purely local vanilla SPA enhancements.
- **VI. Documentation Synchronization**: PASS — `docs/features.md` updated.

## Project Structure

```text
static/
├── finance-status.html         # Add <tfoot id="line-items-foot"></tfoot> to Asset Class Breakdown
├── finance-status.css          # Set .charts-row to 2fr 3fr (40:60) with <=768px mobile stack
└── finance-status.js           # Compute & render Asset Class Breakdown Total row into #line-items-foot
tests/
└── test_finance_status_ui.py   # Assert line-items-foot is present
docs/
└── features.md                 # Document Asset Class Breakdown Total row and 40:60 chart ratio
```

## Complexity Tracking

No constitution violations; no complexity exceptions required.
