---

description: "Task list for System Overview Storage & CPU Cards"
---

# Tasks: System Overview Storage & CPU Cards

**Input**: Design documents from `/specs/032-system-overview-storage-cpu/`
**Prerequisites**: [plan.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/032-system-overview-storage-cpu/plan.md), [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/032-system-overview-storage-cpu/spec.md), [research.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/032-system-overview-storage-cpu/research.md), [data-model.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/032-system-overview-storage-cpu/data-model.md)

**Tests**: Unit tests are included per `SC-001`–`SC-002` (`tests/test_system_info.py`).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: User Story 1 - Internal Storage Card Matching Memory (RAM) Style (Priority: P1) 🎯 MVP

**Goal**: Remove `System Data` from storage telemetry and UI, and render **Internal Storage** with the same gauge layout (`metric-big` percentage, `progress-bg`/`progress-fill` bar, Used / Available / Total GB rows) as **Memory (RAM)**.

**Independent Test**: Verify `get_storage()` excludes `System Data` and `static/index.html` renders the **Internal Storage** card matching **Memory (RAM)**.

### Implementation for User Story 1

- [X] T001 [US1] Remove `("System Data", "/data")` from `get_storage()` in `modules/system_info.py`
- [X] T002 [US1] Replace the Storage card in `static/index.html` with **Internal Storage** (`#storage-pct`, `#storage-bar`, `#storage-used`, `#storage-avail`, `#storage-total`, plus optional `#storage-extra-list`) matching **Memory (RAM)** layout and update `TAB_LOADERS.system` in `static/index.html`
- [X] T003 [P] [US1] Update/add storage assertions in `tests/test_system_info.py` verifying `System Data` is excluded and `Internal Storage` card markup exists

**Checkpoint**: User Story 1 is functional and independently testable

---

## Phase 2: User Story 2 - Live CPU Usage Card Matching Memory (RAM) Style (Priority: P1)

**Goal**: Expose `cpu.percent` in `/api/system` and render a **CPU Usage** card in **System Overview** matching the **Memory (RAM)** card layout.

**Independent Test**: Verify `/api/system` returns `cpu.percent` (with safe `None` fallback) and `static/index.html` renders `#cpu-pct` and `#cpu-bar`.

### Implementation for User Story 2

- [X] T004 [US2] Add `"cpu": {"percent": get_cpu_percent()}` to `system_overview()` in `modules/system_info.py`
- [X] T005 [US2] Add **CPU Usage** card (`#cpu-pct`, `#cpu-bar`) matching **Memory (RAM)** layout and populate it in `TAB_LOADERS.system` (with `"N/A"` / `0%` fallback) in `static/index.html`
- [X] T006 [P] [US2] Add unit tests in `tests/test_system_info.py` verifying `cpu.percent` in `/api/system` and **CPU Usage** card markup in `static/index.html`

**Checkpoint**: User Stories 1 and 2 work independently

---

## Phase 3: User Story 3 - Dark Mode / Light Mode & Visual Consistency (Priority: P2)

**Goal**: Ensure both **Internal Storage** and **CPU Usage** cards use theme CSS variables cleanly across Dark Mode and Light Mode.

**Independent Test**: Verify cards reuse `.card`, `.metric-big`, `.progress-bg`, `.progress-fill`, `.kv-row` without hardcoded dark-only colors.

### Implementation for User Story 3

- [X] T007 [US3] Verify **Internal Storage** and **CPU Usage** cards use existing themed CSS classes (`card`, `metric-big`, `progress-bg`, `progress-fill`, `kv-row`) in `static/index.html`

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Documentation synchronization and final verification

- [X] T008 [P] Update `docs/features.md` and `docs/api.md` to reflect `Internal Storage` (removing `System Data`) and `CPU Usage` (`cpu.percent`) in `/api/system`
- [X] T009 Run `python -m unittest tests.test_system_info -v` and verify all tests pass
