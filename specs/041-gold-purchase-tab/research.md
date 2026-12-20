# Research: Gold Purchase Tab in Finance Status Tracker

## 1. Backend Blueprint & Authentication Integration
- **Decision**: Create `modules/gold_purchase.py` with `bp = Blueprint("gold_purchase", __name__, url_prefix="/api/v1/gold-purchase")` protected via `@bp.before_request @finance_auth_required`, reusing `modules/financial_status.py` connection/error helpers (`_get_connection`, `ValidationError`, `DatabaseUnavailableError`).
- **Rationale**: Automatically discovered by `app.py`, automatically exempted from `CSRFProtect`'s global hook by `init_auth(app)` while enforcing `validate_csrf` for browser sessions and `FINANCE_API_TOKEN` Bearer auth for Postman/scripts, and avoiding duplicated DB connection code.

## 2. Database Schema Design
- **Decision**: Use two PostgreSQL tables initialized lazily (`_ensure_schema`):
  - `gold_scheme_summary` (single-row `id = 1` check constraint) storing `scheme_id`, `store_location`, `scheme_code`, `start_date`, `updated_at`.
  - `gold_purchase_entries` storing `id`, `purchase_date`, `purchase_amount`, `purchase_mode`, `gold_rate`, `weight_grams`, `payment_status`, `created_at`, `updated_at`.
- **Rationale**: Mirrors `prompts.py` lazy initialization and `503` fallback when PostgreSQL is unavailable.

## 3. Weight Auto-Calculation & Confirmation Popups
- **Decision**: Track a `weightManuallyEdited` flag in `static/finance-status.js` for both the Add form and inline Edit row: when `Purchase Amount > 0` and `Gold Rate > 0` and `!weightManuallyEdited`, auto-populate `Weight (g)` as `(amount / rate).toFixed(4)`. Typing directly in `Weight (g)` sets `weightManuallyEdited = true` (resetting when the field is cleared or the form resets). All mutations (`Scheme Save`, `Add Purchase`, `Update Purchase`, `Delete Purchase`) use the existing `openConfirmModal()` popup.
- **Rationale**: Satisfies both automatic gram calculation and manual override while complying with Constitution Principle VIII (Mandatory Confirmation for Data-Modifying UI Actions).
