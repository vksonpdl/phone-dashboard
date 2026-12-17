---

description: "Task list for Project Documentation feature implementation"
---

# Tasks: Project Documentation

**Input**: Design documents from `/specs/005-project-documentation/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/documentation-structure.md`, `quickstart.md`

**Tests**: No new automated test suites requested; existing test suite (`tests/test_system_info.py`) is verified as part of baseline and final validation.

**Organization**: Tasks are grouped by user story to enable independent implementation and verification of each documentation slice.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare documentation directory and ground all facts in the existing codebase

- [X] T001 Create `docs/` directory at repository root (`docs/`)
- [X] T002 Audit `app.py`, `modules/system_info.py`, `modules/wifi.py`, `modules/torrents.py`, `modules/telegram_bot.py`, and `static/index.html` to record exact routes, environment variables, default host/port (`0.0.0.0:8080`), and fallback behaviors

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Confirm baseline verification command works before documenting it

**⚠️ CRITICAL**: Must complete before authoring verification instructions in user story phases

- [ ] T003 Run existing test suite (`python -m unittest discover -s tests`) against `tests/test_system_info.py` to verify documented test commands pass

**Checkpoint**: Codebase inventory complete and baseline tests verified

---

## Phase 3: User Story 1 - Project Overview & Quickstart Guide (Priority: P1) 🎯 MVP

**Goal**: Provide a concise, scannable root `README.md` with project overview, Mermaid end-to-end request sequence flow (`FR-009`), quickstart, configuration/security notes (`FR-008`), and links to `docs/*.md` (`FR-001`, `FR-002`)

**Independent Test**: A new user reads `README.md` and can identify the project's purpose, prerequisites, startup command, security posture, and request flow in under 3 minutes (`SC-001`)

- [X] T004 [US1] Author project summary, core capabilities overview, and Mermaid `sequenceDiagram` (User → Dashboard → Feature Modules → Device/External Services & Fallbacks) in `README.md`
- [X] T005 [US1] Add prerequisites, installation/startup steps (`0.0.0.0:8080`), configuration overview, and security guidance (keep tokens/secrets out of git; restrict exposure to local/trusted networks) in `README.md`
- [X] T006 [US1] Add Documentation Index linking to `docs/features.md`, `docs/api.md`, and `docs/contributing.md` in `README.md`

**Checkpoint**: Root `README.md` is complete and independently usable as the project entry point (MVP)

---

## Phase 4: User Story 2 - Feature & Capability Reference (Priority: P2)

**Goal**: Document all 4 active modules (`system_info`, `wifi`, `torrents`, `telegram_bot`), UI interactions, fallback behaviors, REST JSON endpoints, and environment variables (`FR-003`, `FR-004`, `FR-007`, `FR-008`)

**Independent Test**: An operator compares `docs/features.md` and `docs/api.md` against `modules/*.py` and confirms 100% of capabilities, endpoints, env vars, and fallbacks match (`SC-002`, `SC-004`)

- [X] T007 [P] [US2] Author feature reference for `system_info` and `wifi` (metrics, UI behavior, non-Android/restricted fallbacks) in `docs/features.md`
- [X] T008 [US2] Author feature reference for `torrents` and `telegram_bot` plus Environment Compatibility & Troubleshooting section in `docs/features.md` (depends on T007)
- [X] T009 [P] [US2] Author REST JSON endpoint catalog (`GET /`, `/api/system`, `/api/wifi`, `/api/torrents`, `/api/torrents/<id>/files`, `/api/torrents/<id>/files/<index>`, `/api/telegram/status`) in `docs/api.md`
- [X] T010 [US2] Add environment variables reference and credential/network exposure security guidance in `docs/api.md` (depends on T009)

**Checkpoint**: Both `docs/features.md` and `docs/api.md` are complete and match `modules/*.py`

---

## Phase 5: User Story 3 - Contributor & Maintenance Governance Guide (Priority: P3)

**Goal**: Document repository structure, Blueprint auto-discovery, extension conventions, test execution, and the mandatory Documentation Synchronization policy & checklist (`FR-005`, `FR-006`)

**Independent Test**: A contributor reads `docs/contributing.md` and can identify module conventions, verification steps, and the mandatory documentation-review checklist (`SC-003`)

- [X] T011 [US3] Author repository layout, `app.py` Blueprint auto-discovery explanation, and module conventions (error resilience, minimalist dependencies) in `docs/contributing.md`
- [X] T012 [US3] Add verification/test instructions and the mandatory Documentation Synchronization policy & change-review checklist (aligned with `.specify/memory/constitution.md` v1.1.0) in `docs/contributing.md` (depends on T011)

**Checkpoint**: `docs/contributing.md` is complete and enforces the constitution's documentation-sync rule

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final accuracy, link, and quickstart validation across all documentation files

- [X] T013 [P] Verify all cross-references and relative Markdown links across `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md`
- [ ] T014 Execute validation scenarios in `specs/005-project-documentation/quickstart.md` (verify routes/env vars against `modules/*.py`, Mermaid syntax in `README.md`, security/governance checklists, and `python -m unittest discover -s tests`)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — starts immediately
- **Foundational (Phase 2)**: Depends on Setup (`T001`–`T002`)
- **User Stories (Phase 3–5)**: Depend on Foundational (`T003`)
  - `US1` (`README.md`), `US2` (`docs/features.md`, `docs/api.md`), and `US3` (`docs/contributing.md`) touch separate files and can run in parallel or sequentially by priority (`P1 → P2 → P3`)
- **Polish (Phase 6)**: Depends on `US1`, `US2`, and `US3` completion

### Parallel Opportunities

- Within `US2`: `T007` (`docs/features.md`) and `T009` (`docs/api.md`) target different files and can run in parallel.
- Across stories: `US1` (`README.md`), `US2` (`docs/features.md`, `docs/api.md`), and `US3` (`docs/contributing.md`) can be authored in parallel once `T002`–`T003` finish.

---

## Parallel Example: User Story 2

```text
Parallel batch 1:
- T007 [P] [US2] Author feature reference for system_info and wifi in docs/features.md
- T009 [P] [US2] Author REST JSON endpoint catalog in docs/api.md

Sequential follow-up:
- T008 [US2] Complete torrents, telegram_bot, and troubleshooting in docs/features.md
- T010 [US2] Complete env vars and security notes in docs/api.md
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) + Phase 2 (Foundational)
2. Complete Phase 3 (User Story 1 — `README.md`)
3. Validate `README.md` independently against `SC-001`

### Incremental Delivery

1. Deliver `README.md` (US1 — MVP)
2. Deliver `docs/features.md` and `docs/api.md` (US2)
3. Deliver `docs/contributing.md` (US3)
4. Run Phase 6 cross-check and `quickstart.md` validation
