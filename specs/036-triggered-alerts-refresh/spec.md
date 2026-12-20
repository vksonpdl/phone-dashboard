# Feature Specification: Triggered Alerts Tab & Auto-Refresh Countdown

**Feature Branch**: `036-triggered-alerts-refresh`

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "Update the Patoli MotoHub dashboard with the following changes: in the Alerts section, remove the Configured Alert Rules block, rename the Alerts tab to Triggered Alerts, and reposition it immediately after the Telegram Actions tab. Additionally, change the default auto-refresh interval from 10 seconds to 30 seconds, and add a visual progress bar to indicate the countdown for each refresh cycle."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reorganize Alerts Tab as "Triggered Alerts" Without Configured Rules Block (Priority: P1)

An operator opens Patoli MotoHub-dashboard and sees the **Triggered Alerts** tab positioned immediately after the **Telegram Actions** tab. Opening **Triggered Alerts** displays the triggered system and application alerts table directly without the redundant **Configured Alert Rules** block.

**Why this priority**: Removing the duplicate **Configured Alert Rules** block (whose rules are already covered under **Telegram Actions**) declutters the alerts log view and makes the tab label accurately reflect its purpose as a log of triggered alerts.

**Independent Test**: Open Patoli MotoHub-dashboard, inspect the tab order (`System Overview`, `Torrent Status`, `Wi-Fi Dashboard`, `Telegram Actions`, `Triggered Alerts`), click **Triggered Alerts**, and verify the **Configured Alert Rules** section is absent while the alerts table, sorting, pagination, and Delete / Clear All controls work normally.

**Acceptance Scenarios**:

1. **Given** the user loads Patoli MotoHub-dashboard, **When** they view the navigation tabs, **Then** the former **Alerts** tab is named **Triggered Alerts** and appears immediately after **Telegram Actions**.
2. **Given** the user selects the **Triggered Alerts** tab, **When** the panel renders, **Then** the **Configured Alert Rules** block is no longer displayed, and the **System & Application Alerts** table is shown at the top of the panel.

---

### User Story 2 - Default 30s Auto-Refresh & Visual Countdown Progress Bar (Priority: P1)

An operator opens Patoli MotoHub-dashboard and sees auto-refresh defaulting to **30s**, accompanied by a smooth visual progress bar showing how much time remains until the next automatic data refresh.

**Why this priority**: Extending the default interval from 10s to 30s reduces unnecessary polling load on the phone, while a countdown progress bar gives immediate visual feedback on when the next refresh will occur (or when auto-refresh is paused/off).

**Independent Test**: Load the dashboard without changing settings, verify the auto-refresh selector defaults to **30s**, watch the countdown progress bar advance smoothly over the 30-second cycle and reset on refresh (and also reset when switching intervals, clicking manual refresh, or pausing when **Off** is selected).

**Acceptance Scenarios**:

1. **Given** a user loads Patoli MotoHub-dashboard, **When** the header controls initialize, **Then** the auto-refresh interval defaults to **30 seconds** (`30s`).
2. **Given** an active auto-refresh interval (e.g., `5s`, `10s`, `30s`, or `60s`), **When** the countdown runs, **Then** a visual progress bar continuously indicates the remaining time / cycle progress and resets cleanly when each refresh completes.
3. **Given** the user clicks the manual refresh button or changes the auto-refresh interval, **When** the action occurs, **Then** the countdown progress bar immediately resets to match the newly started cycle (or hides/empties cleanly when **Off** is selected).

---

### Edge Cases

- What happens when the user selects **Off** in the auto-refresh selector? The countdown timer stops and the visual progress bar resets to 0% (or displays an inactive/paused state) without advancing.
- What happens when the user switches tabs? The active auto-refresh countdown continues on the selected interval and resets smoothly on each tab refresh.
- What happens when the user toggles between Dark Mode and Light Mode? The **Triggered Alerts** tab and the countdown progress bar adapt cleanly to the active theme colors.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Patoli MotoHub-dashboard MUST remove the **Configured Alert Rules** block from the alerts panel.
- **FR-002**: Patoli MotoHub-dashboard MUST rename the **Alerts** navigation tab to **Triggered Alerts**.
- **FR-003**: Patoli MotoHub-dashboard MUST position the **Triggered Alerts** tab immediately after the **Telegram Actions** tab in the navigation bar.
- **FR-004**: Patoli MotoHub-dashboard MUST set the default auto-refresh interval to **30 seconds** (`30s`) instead of **10 seconds** (`10s`).
- **FR-005**: Patoli MotoHub-dashboard MUST display a visual progress bar in the dashboard header/controls area that indicates the countdown progress for each active auto-refresh cycle.
- **FR-006**: The countdown progress bar MUST reset on every automatic or manual refresh, adapt to interval changes (`5s`, `10s`, `30s`, `60s`), remain idle/reset when auto-refresh is set to **Off**, and respect both Light Mode and Dark Mode styling.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The **Triggered Alerts** tab appears immediately after **Telegram Actions** in the navigation bar, and zero **Configured Alert Rules** elements appear in the alerts panel.
- **SC-002**: Initial page load defaults the auto-refresh interval to **30 seconds** (`30s`), reducing default background polling frequency by 3x compared to the previous 10-second default.
- **SC-003**: The visual countdown progress bar updates smoothly throughout each active refresh cycle and resets accurately within 100ms of manual refresh or interval change.
- **SC-004**: All existing alert management workflows (sorting, pagination, single delete, clear all with confirmation) and Light/Dark Mode theming continue to function without regression.

## Assumptions

- Alert rule definitions remain documented in the **Telegram Actions** tab and project documentation; only the duplicate **Configured Alert Rules** block in the alerts tab is removed.
- The `5s`, `10s`, `30s`, `60s`, and `Off` options remain available in the auto-refresh selector, with `30s` becoming the default selected option.
