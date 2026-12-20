# UI & API Integration Contract: Creation Modals

## Tab 1: Finance Summary Updater (`#tab-add`)

- **Trigger Button**: `#updater-open-add-modal-btn` (`+ Add New Record`) in `#tab-add .toolbar-actions`.
- **Modal Dialog**: `#updater-add-modal` containing `#updater-add-close-btn`, `#updater-modal-banner`, `#updater-add-empty-msg`, `#updater-add-form` (`#updater-add-fund`, `#updater-add-asset`, `#updater-add-status`), `#updater-add-cancel-btn`, and `#updater-add-submit`.
- **Submission**: `POST /api/v1/financial-status` via `financeFetch(...)` (preserving session auth & `X-CSRFToken`). On success: close & reset `#updater-add-modal`, show success banner on `#add-status-banner`, and refresh `loadUpdaterRecords()` + `loadSummary()`.

## Tab 2: Config Mapping (`#tab-config`)

- **Trigger Button**: `#config-open-add-modal-btn` (`+ Add Asset Class / Type`) in `#tab-config .toolbar-actions`.
- **Modal Dialog**: `#config-add-modal` containing `#config-add-close-btn`, `#config-modal-banner`, `#config-add-form` (`#config-asset-name`, `#config-fund-checkboxes`), `#config-add-cancel-btn`, and `#config-add-submit`.
- **Submission**: `POST /api/v1/financial-status/mappings` via `financeFetch(...)` (preserving session auth & `X-CSRFToken`). On success: close & reset `#config-add-modal`, show success banner on `#config-status-banner`, and refresh `loadConfigMappings()`, `loadMappings()`, and `loadLookups()`.
