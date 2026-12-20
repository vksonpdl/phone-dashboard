# UI & API Integration Contract: Prompts Creation Modal

- **Trigger Button**: `#prompts-open-add-modal-btn` (`+ Add New Prompt`) in `#tab-prompts .toolbar-actions`.
- **Modal Dialog**: `#prompts-add-modal` containing `#prompts-add-close-btn`, `#prompts-modal-banner`, `#prompts-add-form` (`#prompts-add-title`, `#prompts-add-text`), `#prompts-add-cancel-btn`, and `#prompts-add-submit`.
- **Submission**: `POST /api/v1/prompts` via `financeFetch(...)` (preserving session auth & `X-CSRFToken`) after `requestConfirmation(...)`. On success: close & reset `#prompts-add-modal`, show success banner on `#prompts-status-banner`, and call `loadPrompts()`.
