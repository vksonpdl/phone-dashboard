# Contract: Telegram Power Management Actions

- **Commands / Menu Buttons**:
  - `/shutdown` or `Device Shut Down`
  - `/restart` or `Device Restart`
- **Authorization**:
  - `from_user.id == ALLOWED_USER_ID` (and if `TELEGRAM_CHAT_ID` is configured, `str(chat_id) == TELEGRAM_CHAT_ID.strip()`).
- **Step 1 Response**: Warning message with inline keyboard (`⚠️ Confirm Shut Down` / `❌ Cancel` or `🔄 Confirm Restart` / `❌ Cancel`), valid for 45 seconds.
- **Step 2 Outcomes**:
  - **Confirm (valid & unexpired)**: Sends `"🛑 Shutting down system now..."` or `"🔄 Restarting system now..."`, then executes `execute_power_command(action)`. On failure, sends `"❌ Device <Shut Down|Restart> failed: <detail>"`.
  - **Cancel**: Clears state and sends `"❌ Device <Shut Down|Restart> cancelled."`.
  - **Expired / Intervening Command**: Clears state and sends `"⏱️ ..."` / `"❌ Pending Device ... cancelled due to new command."`.
