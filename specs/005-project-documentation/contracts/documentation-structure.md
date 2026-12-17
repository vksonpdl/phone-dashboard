# Contract: Documentation Structure & Content Standards

**Feature**: `005-project-documentation` | **Date**: 2026-12-17

## File Layout Contract

```text
README.md
docs/
├── features.md
├── api.md
└── contributing.md
```

## Required Content Contracts

### 1. Mermaid Sequence Flow Contract (`README.md`)
- Must use a fenced `mermaid` code block with `sequenceDiagram`.
- Must depict:
  1. `User` requesting dashboard/data
  2. `Dashboard` (`app.py` / `static/index.html`) routing to `Feature Modules` (`modules/*.py`)
  3. `Feature Modules` querying `Device / OS / External Services`
  4. Fallback path when hardware/OS data or external services are unavailable.

### 2. Security & Configuration Contract (`README.md`, `docs/api.md`)
- Must explicitly state:
  - Do not commit API tokens, bot tokens, or credentials to version control.
  - Run/expose the dashboard only on trusted or local networks (`0.0.0.0:8080` binds all interfaces by default).

### 3. Governance Checklist Contract (`docs/contributing.md`)
- Must include a reviewable checklist aligned with Constitution v1.1.0 Principle VI:
  - [ ] Reviewed `README.md` for setup, capability, or flow changes
  - [ ] Reviewed `docs/features.md` for user-facing behavior or fallback changes
  - [ ] Reviewed `docs/api.md` for endpoint, payload, or environment variable changes
  - [ ] Reviewed `docs/contributing.md` for workflow or module convention changes
