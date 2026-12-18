# Interface Contracts: Finance Tracker Reusable Prompts Tab

## 1. `GET /api/v1/prompts`
- Returns `200 OK`: `{"items": [{"id", "title", "promptText", "createdAt", "updatedAt"}, ...]}` ordered by `updated_at DESC, id DESC`.

## 2. `POST /api/v1/prompts`
- Request: `{"title": "...", "promptText": "..."}`
- Returns `201 Created` with created item, `400` on empty/missing fields, `409 Conflict` on duplicate `title`, `503` if DB unavailable.

## 3. `PUT` / `PATCH /api/v1/prompts/<int:prompt_id>`
- Request: `{"title": "...", "promptText": "..."}` (`PATCH` allows partial update of `title` and/or `promptText`; `PUT` requires both).
- Updates `updated_at = CURRENT_TIMESTAMP`.
- Returns `200 OK` with updated item, `400` on invalid/empty input, `404` if not found, `409 Conflict` if `title` matches another existing prompt.

## 4. `DELETE /api/v1/prompts/<int:prompt_id>`
- Returns `200 OK` (`{"deleted": true, "id": prompt_id}`) or `404 Not Found`.

## 5. Prompts Tab UI (`/finance-status`)
- Tab button `#tab-btn-prompts` (`Prompts`) and panel `#tab-prompts`.
- Toolbar with `#print-prompts-btn` immediately left of `#prompts-refresh-btn`.
- Multi-line `<textarea>` editor (`#prompts-add-form` / inline edit card) and `#prompts-list` cards with `white-space: pre-wrap` body, **Copy**, **Edit**, and **Delete** buttons.
- Insert, Update (Save), and Delete all require **Confirm** via `#updater-confirm-modal` (`requestConfirmation()`).
