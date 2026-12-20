# Phase 0 Research: Gold Purchase Auto-Calculated Weight

## Decisions

### 1. Server-Side Authoritative Weight Calculation
- **Decision**: Update `_validate_entry_payload(data)` in `modules/gold_purchase.py` to always compute `weight_grams = round(purchase_amount / gold_rate, 4)` after validating `purchase_amount > 0` and `gold_rate > 0`, ignoring any client-supplied `weightGrams`.
- **Rationale**: Previously, `_validate_entry_payload` accepted a client-supplied `weightGrams` if present and only computed `round(purchase_amount / gold_rate, 4)` when omitted. Computing it unconditionally guarantees consistency across UI submissions and direct API calls (e.g., Postman), prevents tampered/mismatched weights, and eliminates any division-by-zero risk because `_parse_positive_float` rejects `<= 0` and non-numeric inputs with `ValidationError` (HTTP 400 JSON).
- **Alternatives considered**: Rejecting requests that include `weightGrams` with HTTP 400. Rejected because ignoring an extraneous field is backwards-compatible with existing API clients while still enforcing authoritative server calculation.

### 2. Frontend Live Preview Element & Formatting
- **Decision**: Replace `<input id="gold-add-weight" ...>` in `static/finance-status.html` with a read-only display element (`<div id="gold-add-weight-preview" class="gold-weight-preview" aria-live="polite">0.0000 g</div>`) and update `static/finance-status.js` to recalculate on `input` events from `gold-add-amount` and `gold-add-rate`, displaying `<value> g` to 4 decimal places when both inputs are `> 0` and `0.0000 g` otherwise.
- **Rationale**: Matches the 4-decimal precision (`NUMERIC(12, 4)` / `round(..., 4)`) stored in PostgreSQL and displayed in the Gold Purchase Details table (`Number(entry.weightGrams).toFixed(4) g`), preventing rounding discrepancies between preview and saved row. Using a non-input element ensures the user cannot edit Weight (g).
- **Alternatives considered**: Using `<input readonly>` instead of a read-only `<div>`/`<span>`. Rejected because the spec explicitly asks to remove the Weight (g) input box and replace it with a read-only preview/helper display.

### 3. Inline Table Row Editing Consistency
- **Decision**: Keep the Weight (g) cell in the Gold Purchase Details table read-only during inline row editing (updating its preview live as the user edits Amount or Rate in the row) and omit `weightGrams` from the `PUT` payload, letting the backend recalculate `weight_grams`.
- **Rationale**: Ensures create (`POST`) and update (`PUT`) behave identically without manual weight entry anywhere in the Gold Purchase tab.
- **Alternatives considered**: Leaving an editable weight input in inline edit mode. Rejected as inconsistent with authoritative server calculation.
