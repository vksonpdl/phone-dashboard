# Feature Specification: Telegram Actions Tab & Cloudflared Cleanup

**Feature Branch**: `035-telegram-actions-cleanup`

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "Implement the following cleanup, dashboard addition, and documentation rule in Patoli MotoHub-dashboard: Remove cloudflared Integration & References ... Add a New Telegram Actions Tab in Patoli MotoHub-dashboard ... Documentation Maintenance Rule (Constitution) ..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add Telegram Actions Reference Tab in Patoli MotoHub Dashboard (Priority: P1)

An operator opens Patoli MotoHub-dashboard and clicks the new **Telegram Actions** tab in the main navigation bar to view a complete, up-to-date reference of all active Telegram bot commands and automated outbound Telegram notifications.

**Why this priority**: Centralizing all interactive Telegram commands and automated outbound alerts directly inside the dashboard gives operators an immediately accessible, single source of truth without needing to inspect source code or separate docs.

**Independent Test**: Open Patoli MotoHub-dashboard, click the **Telegram Actions** tab, verify both the **Bot Commands / Interactive Actions** section and the **Automated Outbound Alerts & Notifications** section render cleanly, and toggle Dark Mode / Light Mode to confirm visual consistency.

**Acceptance Scenarios**:

1. **Given** the user is on Patoli MotoHub-dashboard, **When** they view the navigation bar, **Then** a **Telegram Actions** tab is present alongside the existing dashboard tabs and matches their styling.
2. **Given** the user selects the **Telegram Actions** tab, **When** the tab content renders, **Then** it displays two clearly separated sections: **Bot Commands / Interactive Actions** (listing every supported command restricted to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled, its trigger syntax, description, and expected Telegram reply format) and **Automated Outbound Alerts & Notifications** (listing every automated event that sends a Telegram message, including trigger conditions, alert severity, and whether a reboot or shutdown follows).
3. **Given** the user is viewing the **Telegram Actions** tab, **When** they toggle between Dark Mode and Light Mode, **Then** all cards, tables, badges, and text in the tab adapt cleanly to the active theme.

---

### User Story 2 - Remove Cloudflared Integration & References (Priority: P1)

All `cloudflared` tunnel management functionality, Telegram commands, background timers, alerts, dashboard alert rule entries, and documentation/configuration references are cleanly removed from the application.

**Why this priority**: Removing unused `cloudflared` integration eliminates dead code, removes obsolete Telegram menu buttons and alert rules, and ensures the new **Telegram Actions** reference tab and **Configured Alert Rules** summary reflect only active features.

**Independent Test**: Inspect the Telegram bot menu/handlers, Alerts tab **Configured Alert Rules** summary, and project documentation/configuration to confirm zero `cloudflared` commands, timers, alert rules, or references remain.

**Acceptance Scenarios**:

1. **Given** the Telegram bot is running, **When** an authorized user opens the bot menu or checks available commands, **Then** `Start cloudflared` and `Stop cloudflared` actions and their background auto-termination timers and `WARN` alerts are completely absent.
2. **Given** the user opens the **Alerts** tab in Patoli MotoHub-dashboard, **When** they inspect the **Configured Alert Rules** summary, **Then** the `Cloudflared Start/Stop Failures` entry is no longer listed.
3. **Given** any project documentation, API/Swagger documentation, or configuration files, **When** searched for `cloudflared` references, **Then** no active `cloudflared` references remain.

---

### User Story 3 - Enforce Telegram Actions Documentation Maintenance Rule (Priority: P2)

A clear governance and development rule is established in the project's constitution, documentation, and on the **Telegram Actions** tab itself requiring that any future addition, modification, or removal of Telegram commands, outbound alerts, or automated Telegram messages must also update the **Telegram Actions** tab in the same change.

**Why this priority**: Ensuring documentation synchronization as a mandatory project rule prevents the new **Telegram Actions** tab from drifting out of date as future Telegram features are added or modified.

**Independent Test**: Verify that the rule is explicitly documented in the project constitution, project documentation/README, and as a visible note on the **Telegram Actions** tab.

**Acceptance Scenarios**:

1. **Given** a contributor reviews the project constitution or documentation, **When** they look for Telegram change guidelines, **Then** they find an explicit rule stating that any change to Telegram bot commands, outbound alerts, or automated Telegram messages must update the **Telegram Actions** tab in Patoli MotoHub-dashboard in the same change.
2. **Given** an operator views the **Telegram Actions** tab, **When** they read the tab's maintenance note, **Then** it clearly states that the tab must be kept synchronized whenever Telegram actions or alerts change.

---

### Edge Cases

- What happens when `Start cloudflared` or `Stop cloudflared` text is sent to the Telegram bot after removal? The bot no longer treats them as tunnel commands and handles them as unrecognized input.
- What happens on narrow/mobile screens when the **Telegram Actions** tab is added to the dashboard navigation bar? The tab navigation wraps or scrolls cleanly without overlapping or clipping tab labels.
- What happens when `TELGRAM_BOT_ENABLE` is disabled? The **Telegram Actions** tab remains viewable as a read-only reference in the dashboard and clearly notes that interactive commands and outbound Telegram messages are only active when `TELGRAM_BOT_ENABLE` is enabled and restricted to `ALLOWED_USER_ID`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST remove all `cloudflared` tunnel management functionality, including Telegram bot commands/buttons (`Start cloudflared`, `Stop cloudflared`), background auto-termination timers, subprocess management logic, and associated `WARN` alerts.
- **FR-002**: System MUST remove the `Cloudflared Start/Stop Failures` entry from the **Configured Alert Rules** summary in the **Alerts** tab of Patoli MotoHub-dashboard.
- **FR-003**: System MUST remove all `cloudflared` references from project documentation, API/Swagger documentation, and configuration files.
- **FR-004**: Patoli MotoHub-dashboard MUST include a new **Telegram Actions** tab in its navigation bar that matches the existing tab layout, styling, and Dark Mode / Light Mode theme.
- **FR-005**: The **Telegram Actions** tab MUST display a **Bot Commands / Interactive Actions** section documenting every active Telegram bot command and interactive action (noting restriction to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled), including its trigger syntax, description, and expected Telegram reply format.
- **FR-006**: The **Telegram Actions** tab MUST display an **Automated Outbound Alerts & Notifications** section documenting every automated event that sends a Telegram message (including Application Startup notification with Device Info, Torrent Completion notification, Low Battery `WARN`/`ERROR`, High Temperature `ERROR`, and CPU/Memory `WARN`/`ERROR`, plus any active scheduled messages), specifying trigger conditions, alert severity, and whether a reboot or shutdown follows.
- **FR-007**: The **Telegram Actions** tab MUST display a visible note reminding contributors that any addition, modification, or removal of Telegram bot commands, outbound alerts, or automated Telegram messages must also update the **Telegram Actions** tab in the same change.
- **FR-008**: Project governance (constitution) and project documentation (such as README/docs and relevant comments) MUST explicitly include the rule that any future addition, modification, or removal of Telegram bot commands, outbound alerts, or automated Telegram messages requires updating the **Telegram Actions** tab in Patoli MotoHub-dashboard in the same change.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Zero active `cloudflared` references, commands, timers, or alert rules remain in application code, dashboard UI, configuration files, or user/API documentation.
- **SC-002**: 100% of active Telegram bot commands/interactive actions and 100% of automated outbound Telegram alerts/notifications are accurately documented in the **Telegram Actions** tab of Patoli MotoHub-dashboard.
- **SC-003**: The **Telegram Actions** tab renders cleanly in both Light Mode and Dark Mode and across desktop and mobile viewport widths without layout overlap.
- **SC-004**: The Telegram Actions documentation synchronization rule is present in the project constitution, project documentation, and as a note within the **Telegram Actions** tab.

## Assumptions

- Removing `cloudflared` does not require deleting historical `SPEC` folders under `specs/030-telegram-cloudflared-tunnel/`, as `specs/` serves as a historical record of past specifications; cleanup targets active application code, tests, dashboard UI, configuration, and active project/API documentation.
- The **Telegram Actions** tab is a read-only reference view in the dashboard and does not execute Telegram commands directly from the browser (no data-modifying buttons are added, so confirmation popups are not applicable).
- Active Telegram bot commands and outbound alerts will be inventoried directly from the current codebase during planning/implementation so no active command or notification is missed.
