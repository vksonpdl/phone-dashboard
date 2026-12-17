# Research: Project Documentation

**Feature**: `005-project-documentation` | **Date**: 2026-12-17

## Decisions

### 1. Documentation Format & Tooling
- **Decision**: Author all project documentation in plain GitHub-Flavored Markdown (`README.md` + `docs/*.md`) with embedded Mermaid diagrams.
- **Rationale**: Aligns with Constitution Principles II (Lightweight Vanilla Frontend) and IV (Minimalist Dependency Policy) — requires zero static-site generators, build pipelines, or extra Python/Node dependencies, and renders natively in GitHub and modern editors.
- **Alternatives considered**:
  - MkDocs / Sphinx: Rejected because it introduces external tooling dependencies and build steps contrary to the minimalist policy.
  - Single monolithic `README.md`: Rejected during clarification (`Q1 -> B`) because modular `docs/` files keep the entry point scannable while allowing dedicated feature, API, and contributor references.

### 2. Modular Documentation Layout
- **Decision**: Use a root `README.md` paired with three focused guides under `docs/`:
  - `README.md`: Overview, Mermaid end-to-end request sequence flow, prerequisites, quickstart, configuration/security summary, and links to `docs/`.
  - `docs/features.md`: User-facing capabilities (`system_info`, `wifi`, `torrents`, `telegram_bot`), UI interactions, and non-Android/restricted-environment fallbacks.
  - `docs/api.md`: REST JSON endpoint reference (`/`, `/api/system`, `/api/wifi`, `/api/torrents`, `/api/torrents/<id>/files`, `/api/torrents/<id>/files/<index>`, `/api/telegram/status`) and environment variables.
  - `docs/contributing.md`: Project structure, module auto-discovery pattern, running tests (`unittest`/`pytest`), and mandatory Documentation Synchronization policy + change-review checklist.
- **Rationale**: Maps 1:1 to the three user stories in `spec.md` (P1 Quickstart, P2 Feature/API Reference, P3 Contributor & Governance Guide) and keeps each document concise and maintainable.
- **Alternatives considered**:
  - Adding a separate `docs/architecture.md` and `PR_TEMPLATE`: Rejected during clarification (`Q3 -> A`, `Q4 -> B`) to keep governance in `docs/contributing.md` and the sequence flow diagram directly in `README.md`.

### 3. Codebase Grounding for Accuracy (`FR-007`)
- **Decision**: Inspect `app.py`, `modules/*.py`, `static/index.html`, and `tests/test_system_info.py` directly before authoring documentation so every documented route, environment variable, default port (`8080`), and fallback behavior reflects the actual codebase.
- **Rationale**: Prevents documentation drift or hallucinated endpoints/flags (`SC-004`).
- **Alternatives considered**:
  - Documenting from memory or prior specs alone: Rejected because `001`–`004` specs may differ from implemented details in `modules/`.
