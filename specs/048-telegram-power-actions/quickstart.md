# Quickstart Validation Guide: Telegram Power Actions

## Automated Validation

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_telegram_power_actions tests.test_system_monitor -v
```

Expected outcomes:
- Initiating `/shutdown` or `/restart` sends inline Confirm/Cancel buttons without calling OS power commands.
- Confirming sends the final Telegram notification before calling `execute_power_command`.
- Cancelling, sending another command, or exceeding the 45s TTL aborts without executing OS power commands.
- Unauthorized users/chats are rejected; OS command failures are logged and reported to Telegram.
