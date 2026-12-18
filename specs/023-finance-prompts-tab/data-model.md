# Data Model: Finance Tracker Reusable Prompts Tab

## Table: `prompts`

- `id`: `BIGSERIAL PRIMARY KEY`
- `title`: `VARCHAR(200) NOT NULL UNIQUE`
- `prompt_text`: `TEXT NOT NULL`
- `created_at`: `TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP`
- `updated_at`: `TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP`

## Validation Rules
- `title`: Must be a non-empty string after trimming; unique across all rows (enforced on both `POST` and `PUT`/`PATCH`).
- `promptText`: Must be a string with non-whitespace content (`promptText.strip() != ""`); newlines and indentation are preserved verbatim.
