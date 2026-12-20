# Implementation Plan: Triggered Alerts Tab & Auto-Refresh Countdown

**Branch**: `036-triggered-alerts-refresh` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/036-triggered-alerts-refresh/spec.md)

**Input**: Feature specification from `/specs/036-triggered-alerts-refresh/spec.md`

## Summary

Update Patoli MotoHub-dashboard (`static/index.html`, `static/style.css`, `tests/test_alerts.py`, `docs/features.md`): remove the `#configured-alert-rules` block from `#tab-alerts`, rename the **Alerts** tab to **Triggered Alerts** and move it immediately after **Telegram Actions**, change the default auto-refresh interval from `10s` (`10000`) to `30s` (`30000`), and add a smooth `requestAnimationFrame`-driven countdown progress bar (`#refresh-progress-bar`) in the header that resets on automatic/manual refreshes and clears when `Off`.

## Technical Context

**Language/Version**: Vanilla HTML5 / CSS3 / JavaScript (frontend), Python 3.x `unittest` (tests)

**Primary Dependencies**: None added (reuses existing vanilla frontend and Flask static serving)

**Storage**: N/A

**Testing**: `python -m unittest tests.test_alerts tests.test_system_info -v`

**Target Platform**: Android/Termux (`phone-dashboard`) and desktop/mobile browsers

**Project Type**: Modular Flask web app with vanilla static frontend

**Performance Goals**: 60fps `requestAnimationFrame` progress bar with 3x lower default polling load (`30s` vs `10s`)

**Constraints**: Must follow Vanilla Frontend (Principle II), Documentation Synchronization (Principle VI), and existing `data-tab="alerts"` / `#tab-alerts` selectors

**Scale/Scope**: 4 files (`static/index.html`, `static/style.css`, `tests/test_alerts.py`, `docs/features.md`)

## Constitution Check

- **I. Modular Blueprint Architecture**: PASS — no backend changes.
- **II. Lightweight Vanilla Frontend**: PASS — plain HTML/CSS/JS.
- **III–V. Resilience, Minimalism, Simplicity**: PASS — zero dependencies, minimal diff.
- **VI. Documentation Synchronization**: PASS — `docs/features.md` updated to reflect **Triggered Alerts** tab and removal of **Configured Alert Rules**.
- **VII–X. Gating, Confirmation, Alerting, Telegram Actions Sync**: PASS — all existing alert confirmation popups and Telegram Actions tab remain intact.

## Project Structure

### Documentation (this feature)

```text
specs/036-triggered-alerts-refresh/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── ui-triggered-alerts-refresh.md
└── tasks.md
```

### Source Code (repository root)

```text
static/
├── index.html          # Rename & reorder Triggered Alerts tab, remove Configured Alert Rules, default 30s, add refresh progress bar + JS
└── style.css           # Header countdown progress bar styles (Light/Dark theme)
tests/
└── test_alerts.py      # Update UI assertions for Triggered Alerts, removed rules card, 30s default, and progress bar
docs/
└── features.md         # Update Alerts section to Triggered Alerts (without Configured Alert Rules summary)
```

## Complexity Tracking

No constitution violations.
