# UI Contract: Vehicle Loan Summary Card

- **Container**: `<div class="card gold-scheme-card">` inside `#tab-vehicle-loan`.
- **Header**: `.gold-scheme-header` with `<h2 class="section-title" style="margin:0;">Loan Summary</h2>` and `.gold-scheme-actions` containing `<button id="vehicle-loan-edit-btn" class="btn btn-sm" type="button">Edit</button>`.
- **Grid**: `<div class="gold-scheme-grid" id="vehicle-loan-grid">` containing 10 `.gold-scheme-field` blocks (each with `.gold-field-label` and `.gold-field-val` using existing `#vl-*` IDs).
