# Interface Contracts: Updater Confirmation Popup & Migration Cleanup

## 1. Finance Summary Updater Confirmation Modal (`/finance-status`)

- **Triggering Actions**:
  - **Add Record** (`#updater-add-form` submit, after client-side validation passes)
  - **Edit Save** (`Save` button on an inline-edited row, after integer validation passes)
  - **Delete** (`Delete` button on a record row)
- **Modal Elements**:
  - `#updater-confirm-modal` (`role="dialog"`, `aria-modal="true"`)
  - `#updater-confirm-title` and `#updater-confirm-message` summarizing the action, period, fund type, asset class, and balance
  - `#updater-confirm-btn` (**Confirm**): closes modal and executes the `POST` / `PUT` / `DELETE` request, then refreshes both **Finance Summary Updater** and **Index / Summary**
  - `#updater-cancel-btn` (**Cancel**): closes modal and aborts without making any API request or data change

## 2. Application Startup (`app.py`)

- Starts without importing or invoking `migrations/migrate_fixed_to_emergency_fund.py`.
