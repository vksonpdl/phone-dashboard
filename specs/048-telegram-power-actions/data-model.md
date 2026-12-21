# Data Model: Telegram Device Shut Down & Restart Actions

- **Pending Confirmation State (`_pending_power_confirmations[chat_id]`)**:
  - `action` (`"shutdown"` | `"restart"`)
  - `expires_at` (`float`, `time.monotonic() + 45.0`)
- **Power Execution Result**: `(ok: bool, detail: str)` returned by `execute_power_command(action)`.
