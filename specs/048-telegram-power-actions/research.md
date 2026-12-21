# Phase 0 Research: Telegram Device Shut Down & Restart Actions

## Decisions

### 1. Inline Keyboard Callback for Two-Step Confirmation
- **Decision**: Use `telebot.types.InlineKeyboardMarkup` with `callback_data` values `power_confirm:shutdown`, `power_cancel:shutdown`, `power_confirm:restart`, and `power_cancel:restart`, paired with `@bot.callback_query_handler`.
- **Rationale**: Inline buttons prevent accidental double-taps on reply keyboard buttons and give explicit `⚠️ Confirm Shut Down` / `🔄 Confirm Restart` vs. `❌ Cancel` choices.

### 2. Pending State with 45-Second TTL & Intervening-Command Abort
- **Decision**: Store `_pending_power_confirmations[chat_id] = {"action": action, "expires_at": time.monotonic() + 45.0}` under a `threading.Lock()`. Any intervening command/text handler clears pending state and notifies the user; expired callbacks (>45s) are rejected cleanly.
- **Rationale**: Thread-safe against concurrent Telegram polling/callbacks and prevents stale confirmation buttons from triggering a reboot/shutdown minutes later.

### 3. Shared Termux Root Power Helper in `modules/system_monitor.py`
- **Decision**: Implement `execute_power_command(action)` in `modules/system_monitor.py` supporting `SYSTEM_SHUTDOWN_CMD` / `SYSTEM_RESTART_CMD` overrides, defaulting to `["tsu -c 'svc power shutdown'", "tsu -c 'reboot -p'"]` for shutdown and `["tsu -c 'svc power reboot'", "tsu -c 'reboot'"]` for restart, returning `(ok, detail)`.
- **Rationale**: Keeps `execute_device_restart()` DRY, works on rooted Termux/Android devices, and reports permission/missing-binary failures cleanly to Telegram.
