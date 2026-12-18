# Feature Specification: Updater Confirmation Popup & Migration Cleanup

**Feature Branch**: `018-updater-confirm-and-cleanup`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Update the Finance Status Tracker with the following two changes: Add Confirmation Popup to 'Finance Summary Updater': Enhance the 'Finance Summary Updater' tab to display a confirmation popup whenever the user clicks the Add Record, Edit, or Delete button. The popup should prompt the user to confirm the action and include both a Confirm button and a Cancel button. Clicking Confirm should proceed with and complete the requested action (add, update, or delete), while clicking Cancel should close the popup and cancel the action without making any changes. Remove Completed Migration Script: Remove the migration script that was previously introduced to reassociate any 'Fixed' snapshots to 'Emergency Fund' and delete 'Fixed' from the type_of_fund table, as this migration has already been completed."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Confirmation Popup for Finance Summary Updater Actions (Priority: P1)

A user working in the **Finance Summary Updater** tab wants a confirmation popup before any add, update, or delete operation executes so they can review the pending action and avoid accidental data changes or deletions.

**Why this priority**: Preventing unintended mutations or deletions directly protects financial snapshot data integrity.

**Independent Test**: Can be tested in **Finance Summary Updater** by triggering Add Record, Edit (Save), and Delete: verifying a confirmation popup appears with **Confirm** and **Cancel** buttons, clicking **Cancel** closes the popup without changing data, and clicking **Confirm** completes the add, update, or delete and refreshes the view.

**Acceptance Scenarios**:

1. **Given** the user fills in a valid new record in **Finance Summary Updater** and clicks **Add Record**, **When** the confirmation popup appears, **Then** clicking **Cancel** closes the popup without saving, whereas clicking **Confirm** submits the new record and refreshes the table and **Index / Summary**.
2. **Given** the user edits an existing row's `Current Status` and submits the update, **When** the confirmation popup appears, **Then** clicking **Cancel** closes the popup without modifying the record, whereas clicking **Confirm** saves the update and refreshes the table and **Index / Summary**.
3. **Given** the user clicks **Delete** on an existing row, **When** the confirmation popup appears, **Then** clicking **Cancel** closes the popup without deleting the record, whereas clicking **Confirm** deletes the record and refreshes the table and **Index / Summary**.

---

### User Story 2 - Remove Completed Fixed Fund-Type Migration Script (Priority: P2)

A maintainer running the application wants the completed `Fixed` → `Emergency Fund` migration script and its startup invocation removed so startup stays lean and free of obsolete one-time migration code.

**Why this priority**: The migration has already completed in production, so removing dead startup migration code simplifies maintenance and startup execution.

**Independent Test**: Can be tested by verifying the migration script and its startup hook are removed, the application starts cleanly without invoking any `Fixed` migration, and all remaining tests pass.

**Acceptance Scenarios**:

1. **Given** the application starts up, **When** startup initialization runs, **Then** no `Fixed` → `Emergency Fund` migration script exists or executes.
2. **Given** the repository documentation and test suite, **When** reviewing project files after cleanup, **Then** obsolete references and tests tied exclusively to the removed migration script are cleaned up while all active Financial Status and UI tests pass.

---

### Edge Cases

- **Invalid Input Before Confirmation**: If the user enters invalid/missing input on **Add Record** or **Edit** (e.g., empty or non-integer `Current Status`), validation rejects it before showing the confirmation popup.
- **Dismissing Popup**: Clicking **Cancel** (or pressing `Escape` / clicking outside the dialog) closes the confirmation popup cleanly without leaving stale pending actions for subsequent clicks.
- **Repeated Actions After Cancel**: Canceling one action and then triggering a different action (e.g., Cancel Delete, then Confirm Add) must execute only the newly confirmed action.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: **Finance Summary Updater** MUST display an in-page confirmation popup before executing any **Add Record**, **Update (Edit Save)**, or **Delete** action.
- **FR-002**: The confirmation popup MUST describe the pending action (action type, period, fund type, asset class, and balance where applicable) and provide both a **Confirm** button and a **Cancel** button.
- **FR-003**: Clicking **Confirm** MUST close the popup and execute the requested add, update, or delete operation, refreshing the **Finance Summary Updater** table and **Index / Summary** on success.
- **FR-004**: Clicking **Cancel** MUST close the popup and abort the requested action without sending any change or modifying any data.
- **FR-005**: System MUST remove the completed `Fixed` → `Emergency Fund` migration script, its startup invocation, and any migration-specific tests/documentation references while keeping all active Financial Status features intact.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of add, update, and delete actions in **Finance Summary Updater** require explicit **Confirm** click before data changes occur, and 100% of **Cancel** actions leave stored records unchanged.
- **SC-002**: Application startup completes with zero references to or execution of the removed `Fixed` migration script.
- **SC-003**: All remaining automated unit and UI tests pass after adding confirmation popup coverage and removing the obsolete migration script.

## Assumptions

- An accessible custom in-page modal dialog (rather than browser `window.confirm`) will be used so the popup matches the dashboard theme and provides explicit **Confirm** and **Cancel** buttons.
- For **Edit**, clicking **Edit** opens the inline numeric editor on the row, and clicking **Save** (or submitting the edited value) triggers the confirmation popup before applying the update.
- Documentation (`docs/features.md` and `README.md`) will be updated alongside implementation per project governance.
