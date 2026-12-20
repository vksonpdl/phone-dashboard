# Bug Assessment: ReferenceError clearBanner is not defined in Finance Status Tracker

- **Slug**: finance-clear-banner-error
- **Created**: 2026-12-20T07:45:30+05:30
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: medium

## Report (verbatim or summarized)

Frontend JavaScript `ReferenceError` (`"Network error: clearBanner is not defined"`) in the Finance Status Tracker UI (including the Gold Purchase tab) when loading data.

## Symptom

When `loadGoldPurchase()` finishes fetching the Scheme Summary and Gold Purchase entries, it calls `clearBanner(goldStatusBanner)` inside the `try` block. Because `clearBanner` is not defined in `static/finance-status.js`, JavaScript throws `ReferenceError: clearBanner is not defined`, which is caught and displayed as `"Network error: clearBanner is not defined"` in `#gold-status-banner`.

## Reproduction

1. Sign in at `/login` and open `/finance-status`.
2. Click the **Gold Purchase** tab (triggering `loadGoldPurchase()`).
3. Observe `"Network error: clearBanner is not defined"` in `#gold-status-banner` and `ReferenceError: clearBanner is not defined` in the browser console.

## Suspected Code Paths

- `static/finance-status.js:181-189` — `setBanner(el, type, message)` is defined (and clears the banner when `!message`), but `clearBanner(el)` was never defined, and `setBanner` lacks an `if (!el) return;` null guard.
- `static/finance-status.js:1973` — `loadGoldPurchase()` calls `clearBanner(goldStatusBanner)` after rendering data.

## Root Cause Hypothesis

Confidence: **high**. `static/finance-status.js` clears banners via `setBanner(el, "", "")` in all other tabs, whereas `loadGoldPurchase()` at line `1973` called `clearBanner(goldStatusBanner)` without `clearBanner` being defined. An audit of all `Banner` references in `static/finance-status.js` and `static/finance-status.html` confirmed line `1973` is the only `clearBanner` call and no other undefined banner helpers exist.

## Proposed Remediation

**Preferred**:
1. In `static/finance-status.js`, add a null-element guard `if (!el) return;` to `setBanner(el, type, message)` and define `function clearBanner(el) { setBanner(el, "", ""); }` in the shared IIFE scope alongside `setBanner` so every tab and async `fetch()` handler can call `clearBanner(el)` safely.
2. Add an assertion in `tests/test_finance_status_ui.py` verifying `function clearBanner(` is defined in `static/finance-status.js` and handles missing elements safely.

**Files likely to change**:
- `static/finance-status.js`
- `tests/test_finance_status_ui.py`

**Tests to add or update**:
- Assert `function clearBanner(` is defined in `static/finance-status.js` and `if (!el) return;` is present in `setBanner`.

## Risks & Considerations

- None; adding `clearBanner(el)` delegating to null-safe `setBanner(el, "", "")` is non-breaking for all existing tabs.

## Open Questions

None.
