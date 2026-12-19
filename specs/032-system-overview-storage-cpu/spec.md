# Feature Specification: System Overview Storage & CPU Cards

**Feature Branch**: `032-system-overview-storage-cpu`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Update the System Overview tab in Patoli MotoHub-dashboard with the following enhancements: Storage Card Update: Remove the System Data metric/section. Replace it with Internal Storage, styled to match the existing Memory (RAM) display (same look and feel, progress bar/gauge, usage percentage, and used/total figures). CPU Usage Card Addition: Add a CPU Usage display matching the exact look and feel of the existing Memory (RAM) display (consistent layout, progress bar/gauge, and live usage percentage). UI Consistency: Ensure both new/updated metrics match the existing dashboard styling and respect the Dark Mode / Light Mode toggle."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Internal Storage Card Matching Memory (RAM) Style (Priority: P1)

A user viewing the **System Overview** tab in **Patoli MotoHub-dashboard** wants the **System Data** storage metric removed and replaced with **Internal Storage** styled identically to the **Memory (RAM)** card (big usage percentage, progress bar gauge, and used/available/total figures) so storage health is immediately readable.

**Why this priority**: Replacing the redundant System Data metric with a clear Internal Storage gauge makes disk usage scannable at a glance.

**Independent Test**: Can be tested by opening the **System Overview** tab (and inspecting system overview telemetry) and verifying that `System Data` is no longer present, while **Internal Storage** displays a large usage percentage, progress bar gauge, and used/available/total GB figures matching the Memory (RAM) card layout.

**Acceptance Scenarios**:

1. **Given** a user opens **System Overview** in **Patoli MotoHub-dashboard**, **When** system telemetry loads, **Then** **System Data** is omitted and **Internal Storage** renders with a large percentage readout, progress bar gauge, and Used / Available / Total GB rows matching the **Memory (RAM)** card.
2. **Given** Internal Storage path is unavailable on a non-Android host, **When** telemetry is requested, **Then** the card displays safe fallback values (`0%`, `0 GB`) without errors.

---

### User Story 2 - Live CPU Usage Card Matching Memory (RAM) Style (Priority: P1)

A user viewing the **System Overview** tab wants a **CPU Usage** card styled identically to the **Memory (RAM)** card (large usage percentage and progress bar gauge) so they can monitor live CPU load alongside RAM, Storage, Battery, and Mobile Info.

**Why this priority**: Live CPU percentage visibility complements RAM and Storage monitoring and aligns with CPU threshold alerting.

**Independent Test**: Can be tested by requesting system overview telemetry and verifying live CPU percentage is returned (with safe fallback when unavailable), and by opening **System Overview** and verifying the **CPU Usage** card displays the large percentage and progress bar gauge matching **Memory (RAM)**.

**Acceptance Scenarios**:

1. **Given** a user opens **System Overview** in **Patoli MotoHub-dashboard**, **When** system telemetry loads, **Then** a **CPU Usage** card displays the live CPU percentage (`%`) and progress bar gauge matching the **Memory (RAM)** card style.
2. **Given** CPU telemetry is unavailable on a host environment, **When** telemetry is requested, **Then** the **CPU Usage** card displays a safe fallback (`N/A` or `--%` with `0%` bar) without breaking the dashboard.

---

### User Story 3 - Dark Mode / Light Mode & Visual Consistency (Priority: P2)

A user toggling between Dark Mode and Light Mode in **Patoli MotoHub-dashboard** wants the updated **Internal Storage** card and new **CPU Usage** card to match existing card spacing, typography, progress bar colors, and theme variables seamlessly.

**Why this priority**: Keeps the dashboard visually cohesive across themes.

**Independent Test**: Can be tested by toggling Dark Mode and Light Mode on **System Overview** and verifying both cards use theme CSS variables cleanly.

**Acceptance Scenarios**:

1. **Given** the user toggles between Dark Mode and Light Mode, **When** **System Overview** is viewed, **Then** **Internal Storage** and **CPU Usage** cards adapt smoothly using the active theme colors.

---

### Edge Cases

- **Unavailable Internal Storage or CPU Telemetry**: On non-Android/Windows hosts, missing `/data/media/0` or `/proc/stat` must return safe fallback values without raising errors or leaving broken UI bars.
- **External SD Card Storage**: If any external storage volumes are detected alongside Internal Storage, they remain safely rendered without reintroducing `System Data`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System telemetry MUST omit the `System Data` volume and provide `Internal Storage` metrics (`percent`, `used_gb`, `free_gb`/`avail_gb`, `total_gb`) with safe `0` fallbacks when unavailable.
- **FR-002**: System telemetry MUST include live `cpu` usage percentage (with safe `None` / unavailable fallback when `/proc/stat` is inaccessible).
- **FR-003**: The **System Overview** tab in **Patoli MotoHub-dashboard** MUST replace the `System Data` section with an **Internal Storage** card styled identically to **Memory (RAM)** (large percentage, progress bar gauge, Used / Available / Total figures).
- **FR-004**: The **System Overview** tab MUST include a **CPU Usage** card styled identically to **Memory (RAM)** (large percentage and progress bar gauge).
- **FR-005**: Both **Internal Storage** and **CPU Usage** cards MUST match existing dashboard styling and respect the Dark Mode / Light Mode toggle.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of system overview telemetry responses exclude `System Data` and include `Internal Storage` and `cpu` fields with safe fallbacks.
- **SC-002**: **System Overview** renders both **Internal Storage** and **CPU Usage** cards using the same progress-bar gauge layout as **Memory (RAM)** across both Dark Mode and Light Mode.

## Assumptions

- Existing `get_storage()` and `get_cpu_percent()` in `modules/system_info.py` will be updated/reused for `/api/system`.
- Documentation (`docs/features.md`, `docs/api.md`) will be updated alongside implementation per project governance.
