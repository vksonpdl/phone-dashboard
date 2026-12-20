# Phase 0 Research: Gold Purchase Modal & Auto-Calculated Weight

## Decisions

### 1. Reusing `.modal-backdrop` & Layering with Confirmation Modal
- **Decision**: Implement `#gold-add-modal` using the existing `.modal-backdrop` and `.modal-dialog.card` structure in `static/finance-status.html` and `static/finance-status.css`, adding responsive width (`max-width: 560px; width: 100%`), a modal header with a Close (`×`) button, and ensuring `#updater-confirm-modal` sits at a higher `z-index` than `#gold-add-modal`.
- **Rationale**: Reusing the existing modal system guarantees visual consistency with Light/Dark themes and print media hiding (`@media print { .modal-backdrop { display: none; } }`). Layering `#updater-confirm-modal` above `#gold-add-modal` ensures Constitution Principle VIII's confirmation popup appears cleanly on top when the user clicks `+ Add Purchase`.
- **Alternatives considered**: Creating a separate custom modal system or skipping the confirmation modal. Rejected because duplicating modal CSS violates YAGNI and skipping confirmation violates Constitution VIII.

### 2. Modal Dismissal & Form Reset Lifecycle
- **Decision**: Provide a single `openGoldAddModal()` and `closeGoldAddModal()` helper in `static/finance-status.js` wired to: (a) `#gold-open-add-modal-btn` click, (b) Close `×` button (`#gold-add-close-btn`), (c) Cancel button (`#gold-add-cancel-btn`), (d) backdrop click (`e.target === goldAddModal`), (e) `Escape` keydown when modal is open (and `#updater-confirm-modal` is hidden), and (f) post-submission success. `closeGoldAddModal()` hides the modal, resets `goldAddForm`, clears modal-level validation banner if any, and resets `#gold-add-weight-preview` to `0.0000 g`.
- **Rationale**: Centralizing open/close/reset prevents stale form values or previews when reopening the modal.

### 3. Live Weight (g) Preview & Server-Side Authoritative Calculation
- **Decision**: Remove `<input id="gold-add-weight">` from `static/finance-status.html`, render `<div id="gold-add-weight-preview" class="gold-weight-preview" aria-live="polite">0.0000 g</div>` inside `#gold-add-form`, omit `weightGrams` from `POST` and `PUT` payloads in `static/finance-status.js`, and update `_validate_entry_payload(data)` in `modules/gold_purchase.py` to always compute `weight_grams = round(purchase_amount / gold_rate, 4)` (ignoring any client-supplied `weightGrams`).
- **Rationale**: Aligns UI preview precision (`toFixed(4)`) with PostgreSQL `NUMERIC(12, 4)` persistence, prevents division by zero on both client and server, and guarantees authoritative calculation across UI and API callers.
