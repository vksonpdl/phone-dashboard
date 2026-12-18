# Feature Specification: Finance Tracker Reusable Prompts Tab

**Feature Branch**: `023-finance-prompts-tab`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Update the Finance Status Tracker with a new 'Prompts' tab to store, display, and manage reusable prompts (such as the Groww AI mutual fund prompt): Database Table for Prompts (id PK auto-increment, unique non-null title, prompt_text TEXT preserving newlines/indentation/bullet points, created_at and updated_at timestamps); CRUD API Endpoints (GET all prompts, POST insert, PUT/PATCH update by ID, DELETE by ID, validating non-empty title and prompt_text and unique title on both insert and update); New 'Prompts' Tab in Finance Status Tracker matching existing UI style and Dark/Light Mode toggle; Display & Formatting Requirements (fetch via GET API, preserve newlines and bullet points, Copy button per prompt); Manage Prompts with Confirmation Popups (Insert, Update, Delete using multi-line textarea, confirmation popup with Confirm/Cancel before completing API action and refreshing list, or displaying validation error)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Persist & Manage Prompts via CRUD API (Priority: P1)

A user or client needs a database-backed prompt store with full CRUD endpoints so reusable prompts (with unique titles and multi-line formatted text) can be created, listed, updated, and deleted reliably with duplicate-title protection.

**Why this priority**: Persistent storage and validated CRUD APIs are the foundation for the **Prompts** tab.

**Independent Test**: Can be tested by calling the prompts endpoints to create a prompt, list saved prompts, update a prompt's title/body, reject empty fields or duplicate titles (on both insert and update), and delete a prompt by ID.

**Acceptance Scenarios**:

1. **Given** a valid non-empty unique `title` and multi-line `promptText`, **When** a prompt is created, **Then** it is persisted with `createdAt` and `updatedAt` timestamps and returned in subsequent `GET` requests preserving all newlines, indentation, and bullet points.
2. **Given** an existing prompt, **When** a client attempts to insert a duplicate `title` or update another prompt to match an existing `title`, **Then** the system rejects the request with a conflict error and clear message without modifying existing records.

---

### User Story 2 - View & Copy Formatted Prompts in the "Prompts" Tab (Priority: P2)

A user opening the Finance Status Tracker wants a **Prompts** tab matching the dashboard's style and Dark/Light Mode theme that displays all saved prompts with preserved line breaks, indentation, and bullet points, plus a convenient **Copy** button on each prompt.

**Why this priority**: Cleanly viewing and copying multi-line AI prompts is the primary daily workflow.

**Independent Test**: Can be tested by opening the **Prompts** tab, verifying Dark/Light mode styling, verifying multi-line prompts render with preserved newlines and bullets, and clicking **Copy** to copy the prompt text to the clipboard.

**Acceptance Scenarios**:

1. **Given** saved prompts exist in the database, **When** the user opens **Prompts**, **Then** each prompt card displays its title, formatted multi-line text preserving newlines/indentation/bullets, timestamps, and a **Copy** button.
2. **Given** the user toggles Dark Mode / Light Mode, **When** viewing **Prompts**, **Then** all cards, inputs, textareas, buttons, and confirmation dialogs follow the active theme smoothly.

---

### User Story 3 - Insert, Update & Delete Prompts with Confirmation Popups (Priority: P3)

A user in the **Prompts** tab wants multi-line editor controls to insert, update, and delete prompts, with a confirmation popup (**Confirm** / **Cancel**) before each mutation executes so accidental edits or deletions are prevented.

**Why this priority**: Guarding prompt mutations with confirmation popups matches **Finance Summary Updater** and protects carefully crafted prompts.

**Independent Test**: Can be tested in **Prompts** by typing a multi-line prompt in the `<textarea>` and triggering Insert, Edit (Update), and Delete: verifying the confirmation popup appears with **Confirm** and **Cancel**, clicking **Cancel** aborts without changes, and clicking **Confirm** executes the API call and refreshes the list (or shows validation/duplicate errors).

**Acceptance Scenarios**:

1. **Given** valid title and multi-line prompt text in the editor, **When** the user clicks **Add Prompt** (or **Save** when updating), **Then** a confirmation popup appears with **Confirm** and **Cancel**; clicking **Cancel** aborts without changes, while clicking **Confirm** saves to the database and refreshes the list.
2. **Given** a saved prompt card, **When** the user clicks **Delete**, **Then** a confirmation popup appears; clicking **Confirm** removes the prompt and refreshes the list, while clicking **Cancel** keeps the prompt intact.

---

### Edge Cases

- **Empty / Whitespace-Only Title or Prompt**: Submitting empty or whitespace-only `title` or `promptText` is rejected with a clear validation message before or at the API boundary.
- **Duplicate Title on Insert or Update**: Creating a prompt with an existing title or renaming prompt A to match prompt B's title returns a clear duplicate-title error message without modifying data.
- **Empty Prompts List**: When zero prompts exist, the **Prompts** tab displays a clean empty-state message.
- **Clipboard Fallback**: If `navigator.clipboard` is unavailable in an insecure local context, **Copy** falls back gracefully or reports a clear status message.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST create a `prompts` database table with `id` (auto-increment primary key), `title` (unique, non-null), `prompt_text` (`TEXT`, non-null), `created_at`, and `updated_at` timestamps.
- **FR-002**: System MUST expose REST endpoints to retrieve all prompts, insert a new prompt, update an existing prompt by ID (`PUT`/`PATCH`), and delete a prompt by ID (`DELETE`).
- **FR-003**: API MUST validate non-empty `title` and `promptText` on insert and update, and enforce unique `title` on both insert and update (returning `409 Conflict` with a clear error message on duplicates).
- **FR-004**: Finance Status Tracker SPA MUST add a **Prompts** tab matching existing styling, Dark/Light mode, and the toolbar **Print** (left of **Refresh**) pattern.
- **FR-005**: **Prompts** tab MUST fetch prompts via the `GET` API, render prompt content preserving newlines, indentation, and bullet points (`white-space: pre-wrap`), and provide a **Copy** button per prompt.
- **FR-006**: **Prompts** tab MUST provide Insert, Update, and Delete controls using a multi-line `<textarea>` editor and display a confirmation popup (**Confirm** / **Cancel**) before executing any Insert, Update, or Delete API call.

### Key Entities *(include if feature involves data)*

- **Prompt**: Reusable prompt entry (`id`, `title`, `promptText`, `createdAt`, `updatedAt`) with unique `title`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of prompt CRUD operations preserve multi-line formatting (newlines, indentation, bullet points) across database round-trips and UI rendering.
- **SC-002**: 100% of empty-field or duplicate-title insert/update requests are rejected with clear errors without corrupting existing records.
- **SC-003**: 100% of Insert, Update, and Delete actions in **Prompts** require **Confirm** in the confirmation popup before mutating data.
- **SC-004**: All automated backend and UI tests pass after implementation.

## Assumptions

- Prompts endpoints will live under `/api/v1/prompts` (or a dedicated Blueprint `modules/prompts.py` auto-discovered by `app.py`) reusing PostgreSQL connection configuration from `modules/financial_status.py`.
- The existing `#updater-confirm-modal` / `requestConfirmation()` helper in `static/finance-status.js` can be reused for **Prompts** confirmation popups.
- Documentation (`docs/api.md`, `docs/features.md`, `docs/contributing.md`, `README.md`) will be updated alongside implementation per project governance.
