# Research: Finance Tracker Reusable Prompts Tab

## Decision 1: Dedicated `modules/prompts.py` Blueprint

- **Decision**: Create `modules/prompts.py` (`url_prefix="/api/v1/prompts"`) and reuse `_open_connection`, `_is_unique_violation`, `ValidationError`, `ConflictError`, `NotFoundError`, `DatabaseUnavailableError`, and `_error_response` from `modules/financial_status.py`.
- **Rationale**: Follows Constitution Principle I (one domain per Blueprint module, auto-discovered by `app.py`) without duplicating database connection or error-handling logic.
- **Alternatives Considered**: Placing prompt routes inside `modules/financial_status.py`. Rejected to keep Financial Status snapshots and reusable Prompts cleanly separated.

## Decision 2: Preserving Multi-Line Prompt Formatting

- **Decision**: Validate `prompt_text.strip() != ""` without stripping internal newlines or leading indentation from `prompt_text`, store in PostgreSQL `TEXT`, and render inside `<pre class="prompt-body">` with `white-space: pre-wrap; word-break: break-word;`.
- **Rationale**: Preserves bullet lists, indentation, and paragraph spacing faithfully across database round-trips and clipboard copy.
- **Alternatives Considered**: Calling `.strip()` on `prompt_text`. Rejected because leading indentation on the first line would be lost.
