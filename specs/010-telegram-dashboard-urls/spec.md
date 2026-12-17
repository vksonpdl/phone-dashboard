# Feature Specification: Telegram Device Info Dashboard URLs

**Feature Branch**: `010-telegram-dashboard-urls`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "enhance GetDeviceInfo telegram response to return Dashboard URLs as well. #1) Device Monitor : URL should be http://<CurrentIP>:8080 #2) Finance Status Tracker : URL Should be http://<CurrentIP>:8080/finance-status"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Dashboard URLs in Get Device Info Response (Priority: P1)

An authorized Telegram user taps **Get Device Info** (or sends `/deviceinfo`) to check their phone's status and wants the reply to include clickable local-network URLs for both **Device Monitor** (`http://<CurrentIP>:8080`) and **Finance Status Tracker** (`http://<CurrentIP>:8080/finance-status`) so they can open either dashboard directly without typing the IP address.

**Why this priority**: Including ready-to-open links alongside the device's current IP eliminates manual URL typing when the phone's local IP changes on Wi-Fi.

**Independent Test**: Can be fully tested by invoking the device-info formatter with a known current IPv4 address (e.g., `192.168.1.42`) and verifying the message includes `http://192.168.1.42:8080` for Device Monitor and `http://192.168.1.42:8080/finance-status` for Finance Status Tracker alongside all existing device info fields.

**Acceptance Scenarios**:

1. **Given** the device has an active IPv4 address (e.g., `192.168.1.42`), **When** an authorized user requests **Get Device Info** (`/deviceinfo`), **Then** the response includes all existing device, battery, storage, and memory sections plus a **Dashboard URLs** section with `Device Monitor: http://192.168.1.42:8080` and `Finance Status Tracker: http://192.168.1.42:8080/finance-status`.
2. **Given** the device's current IPv4 address is unavailable (`N/A` or empty), **When** an authorized user requests **Get Device Info**, **Then** the response indicates that dashboard URLs are unavailable rather than outputting a broken `http://N/A:8080` link.

---

### Edge Cases

- What happens when the device has no active IPv4 address (`N/A` or empty)? The Dashboard URLs section must display an unavailable notice rather than malformed URLs.
- What happens when an unauthorized Telegram user sends `/deviceinfo`? Unauthorized users continue to be silently ignored.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The **Get Device Info** (`/deviceinfo`) Telegram response MUST include a **Dashboard URLs** section in addition to all existing device, network, battery, storage, and memory details.
- **FR-002**: When a valid current IPv4 address is available, the **Dashboard URLs** section MUST include:
  - **Device Monitor**: `http://<CurrentIP>:8080`
  - **Finance Status Tracker**: `http://<CurrentIP>:8080/finance-status`
- **FR-003**: When no valid IPv4 address is available (`N/A` or empty), the **Dashboard URLs** section MUST clearly indicate that URLs are unavailable instead of constructing invalid links.

### Key Entities

- **Dashboard URLs**: Formatted local-network links (`Device Monitor` and `Finance Status Tracker`) derived from the device's current IPv4 address and standard dashboard port `8080`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of **Get Device Info** responses when a valid IPv4 address is present contain both exact dashboard URLs (`http://<CurrentIP>:8080` and `http://<CurrentIP>:8080/finance-status`).
- **SC-002**: Zero malformed `http://N/A:8080` URLs are emitted when the device IPv4 address is unavailable.
- **SC-003**: All existing **Get Device Info** fields (device model, OS, uptime, IPv4/IPv6, battery, storage, RAM) remain intact.

## Assumptions

- `<CurrentIP>` refers to the device's active local IPv4 address (`phone_ip.ipv4`) rather than IPv6, matching standard local browser URLs.
- The dashboard continues to listen on port `8080`.
- Consistent with Project Constitution Principle VI (Documentation Synchronization), `docs/features.md` will be reviewed and updated to note the Dashboard URLs in `/deviceinfo`.
