# Data Model: Project Documentation

**Feature**: `005-project-documentation` | **Date**: 2026-12-17

## Entities

### 1. Entry-Point Document (`README.md`)
- **Purpose**: First-stop overview, visual request sequence flow, quickstart, and navigation hub.
- **Required Sections**:
  - Project Title & Summary
  - Core Capabilities (high-level list)
  - Request Sequence Flow (Mermaid `sequenceDiagram`: User → Dashboard → Feature Modules → Device/External Services & Fallbacks)
  - Prerequisites & Quickstart (install, run on `0.0.0.0:8080`, open UI)
  - Configuration & Security Notes (env vars, keeping secrets out of git, local/trusted network exposure)
  - Documentation Index (links to `docs/features.md`, `docs/api.md`, `docs/contributing.md`)

### 2. Feature & Compatibility Guide (`docs/features.md`)
- **Purpose**: Operator/end-user reference for all dashboard capabilities and fallback behavior.
- **Required Sections**:
  - System & Device Info (`system_info` — hardware, battery, IP, uptime, fallbacks)
  - Wi-Fi & Network Info (`wifi` — SSID, signal, IP, fallbacks)
  - Torrent Management (`torrents` — listing, file inspection, streaming/download)
  - Telegram Bot Integration (`telegram_bot` — remote commands, status, optional env config)
  - Environment Compatibility & Troubleshooting (non-Android / restricted context behavior)

### 3. API & Configuration Reference (`docs/api.md`)
- **Purpose**: Reference for all HTTP endpoints and runtime environment variables.
- **Required Sections**:
  - Base URL & Conventions (JSON responses, default port `8080`)
  - Endpoint Catalog (`GET /`, `GET /api/system`, `GET /api/wifi`, `GET /api/torrents`, `GET /api/torrents/<id>/files`, `GET /api/torrents/<id>/files/<index>`, `GET /api/telegram/status`)
  - Environment Variables & Security (token/credential handling, non-versioned secrets)

### 4. Contributor & Governance Guide (`docs/contributing.md`)
- **Purpose**: Maintainer/contributor onboarding and change-review enforcement.
- **Required Sections**:
  - Repository Layout & Blueprint Auto-Discovery (`app.py` + `modules/*.py`)
  - Adding or Modifying a Module (conventions, error resilience, no heavy dependencies)
  - Running Tests & Verification
  - Mandatory Documentation Synchronization Policy & Change-Review Checklist (per Constitution Principle VI)

## Relationships

- `README.md` links directly to `docs/features.md`, `docs/api.md`, and `docs/contributing.md`.
- `docs/features.md` cross-references `docs/api.md` for endpoint details.
- `docs/contributing.md` enforces review/updates across `README.md` and all `docs/*.md` files on every code/config change.
