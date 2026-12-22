# Phase 0 Research: Vehicle Loan Summary Card Layout

## Decisions

### 1. Direct Reuse of `.gold-scheme-*` & `.gold-field-*` Classes
- **Decision**: Use `.card.gold-scheme-card`, `.gold-scheme-header`, `.gold-scheme-actions`, `.gold-scheme-grid`, `.gold-scheme-field`, `.gold-field-label`, and `.gold-field-val` directly in `#tab-vehicle-loan` in `static/finance-status.html`.
- **Rationale**: Guarantees 100% visual, typographic, border, spacing, Light/Dark theme, and responsive breakpoint parity with Gold Purchase's Scheme Summary without duplicating CSS rules.
- **Alternatives considered**: Creating `.vehicle-loan-card` / `.vehicle-loan-grid` copies in `static/finance-status.css`. Rejected to avoid CSS duplication.
