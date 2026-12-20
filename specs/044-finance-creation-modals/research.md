# Phase 0 Research: Config Mapping & Summary Updater Creation Modals

## Decisions

### 1. Shared Modal Styling & Z-Index Layering
- **Decision**: Generalize `.gold-add-modal-dialog` styling (or add a shared `.creation-modal-dialog` class alongside `.gold-add-modal-dialog`) in `static/finance-status.css` with `max-width: 580px; max-height: calc(100vh - 32px); overflow-y: auto;`, and place `#updater-add-modal` and `#config-add-modal` before `#updater-confirm-modal` (`z-index: 1100`).
- **Rationale**: Ensures all three creation modals (Gold Purchase, Summary Updater, Config Mapping) share identical Light/Dark theme appearance, mobile scroll safety, print hiding, and confirmation-modal layering.

### 2. Shared Modal Lifecycle Helper in `static/finance-status.js`
- **Decision**: Add a reusable `setupModalDialog({ modal, openBtn, closeBtn, cancelBtn, onOpen, onReset })` helper in `static/finance-status.js` that handles opening, Close (`×`) click, Cancel click, backdrop click (`e.target === modal`), and `Escape` keydown (only when `confirmModal` is hidden), calling `onReset()` on both open and close.
- **Rationale**: Eliminates duplicated modal event-wiring code across `#gold-add-modal`, `#updater-add-modal`, and `#config-add-modal`.

### 3. Modal-Local Banners vs. Tab-Level Banners
- **Decision**: Add `#updater-modal-banner` inside `#updater-add-modal` and `#config-modal-banner` inside `#config-add-modal`. Validation and API error messages while a modal is open render inside the modal's own banner (and clear via `clearBanner(...)` on reset/close); success messages render on the parent tab's banner (`#add-status-banner` / `#config-status-banner`) after closing the modal and refreshing data.
- **Rationale**: Prevents validation/API errors from appearing hidden behind the modal backdrop while showing confirmation cleanly on the tab after the modal closes.
