# Data Model: Prompts Section Creation Modal

No backend data model or PostgreSQL schema changes are introduced. Existing API payload remains unchanged:

- **Create Prompt (`POST /api/v1/prompts`)**:
  `{ "title": "<non-empty string>", "promptText": "<non-empty multi-line string>" }`
