---

description: "Task list for Gold Purchase Dual-Axis Chart"
---

# Tasks: Gold Purchase Dual-Axis Chart

**Input**: Design documents from `/specs/047-gold-purchase-chart/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/gold-purchase-chart-ui.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`)
- Include exact file paths in descriptions

## Phase 1: Setup & Baseline

- [X] T001 Verify existing Gold Purchase UI & API baseline tests in `tests/test_finance_status_ui.py` and `tests/test_gold_purchase.py`

---

## Phase 2: User Story 1 & 2 - Dual-Axis Chart, Tooltips, Live Sync & Empty State (Priority: P1) 🎯 MVP

- [X] T002 [P] [US1] Add `#gold-chart-card` (`.card.chart-card` with `#gold-chart-readout` and `#gold-chart-body`) inside `#tab-gold` directly above `<h2 class="section-title">Gold Purchase Details</h2>` in `static/finance-status.html`
- [X] T003 [P] [US1] Add responsive chart container, floating tooltip (`.gold-chart-wrap`, `.gold-chart-tooltip`), and hover/marker styles respecting Light/Dark theme CSS variables in `static/finance-status.css`
- [X] T004 [US1] Implement `buildGoldChartSeries(entries)` and `renderGoldPurchaseChart()` in `static/finance-status.js`: aggregate same-date entries chronologically, render left Y-axis bars for Purchase Amount (₹) and right Y-axis line+markers for Weight Purchased (g) with legend, empty-state placeholder for 0 entries, single-point support, interactive hover/tap tooltip + readout showing Date, Purchase Amount (₹), Weight Purchased (g), and Gold Rate (₹/g), and call `renderGoldPurchaseChart()` inside `renderGoldEntries()`
- [X] T005 [US2] Add `test_gold_purchase_dual_axis_chart_and_placement` in `tests/test_finance_status_ui.py` verifying `#gold-chart-card` is placed after `.gold-scheme-card` and before `Gold Purchase Details`, `#gold-chart-body` & `#gold-chart-readout` exist, and `renderGoldPurchaseChart` is wired in `static/finance-status.js`

---

## Phase 3: Polish & Cross-Cutting Concerns

- [X] T006 Run `tests.test_finance_status_ui` (`test_gold_purchase_dual_axis_chart_and_placement`, `test_gold_purchase_tab_position_and_controls`, `test_creation_modals_for_updater_and_config`, `test_prompts_creation_modal_and_controls`, `test_finance_status_theme_toggle_consistency`) and `tests.test_gold_purchase` to verify all pass
