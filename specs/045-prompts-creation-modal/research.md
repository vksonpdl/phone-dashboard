# Phase 0 Research: Prompts Section Creation Modal

## Decisions

### 1. Reusing `.creation-modal-dialog` and `setupModalDialog`
- **Decision**: Use `.modal-backdrop` + `.modal-dialog.card.creation-modal-dialog` for `#prompts-add-modal` in `static/finance-status.html` and wire it via `setupModalDialog(...)` in `static/finance-status.js`.
- **Rationale**: `.creation-modal-dialog` already handles desktop `max-width: 580px`, mobile `max-height: calc(100vh - 32px); overflow-y: auto;`, and `#updater-confirm-modal` `z-index: 1100` layering; `setupModalDialog` already handles open, Close `×`, Cancel, Escape (when `confirmModal` is hidden), backdrop click, and reset callbacks.

### 2. Modal-Local Banner (`#prompts-modal-banner`)
- **Decision**: Add `#prompts-modal-banner` inside `#prompts-add-modal` for validation/API errors while the modal is open, clearing it via `clearBanner(promptsModalBanner)` on reset/close, and display the success confirmation on `#prompts-status-banner` after closing `#prompts-add-modal`.
- **Rationale**: Matches `#gold-add-modal`, `#updater-add-modal`, and `#config-add-modal` consistently.
