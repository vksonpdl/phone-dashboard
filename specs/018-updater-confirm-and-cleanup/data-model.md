# Data Model: Updater Confirmation Popup & Migration Cleanup

- **Database Schema**: Unchanged (`type_of_fund`, `asset_class_type`, `financial_status`).
- **Client UI State (`static/finance-status.js`)**:
  - Modal confirmation is transient per user action (`Promise<boolean>` resolved by **Confirm** → `true` or **Cancel** / `Escape` / backdrop click → `false`).
  - No pending mutation state persists across cancellations.
