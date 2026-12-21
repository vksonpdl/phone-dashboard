# Bug Fix: Telegram Power Action Fails With `/system/bin/sh: - : unknown option`

- **Slug**: telegram-power-action-error
- **Fixed**: 2026-12-21T19:16:00+05:30
- **Assessment**: [assessment.md](./assessment.md)
- **Status**: applied

## Summary

Updated `execute_power_command(action)` in `modules/system_monitor.py` to prioritize `/system/bin/reboot` (and `/system/bin/reboot -p` for shutdown), followed by `su -c '/system/bin/reboot...'`, `/system/bin/su -c '/system/bin/reboot...'`, and `su -c 'svc power ...'`, removing the broken `tsu -c` default that caused `/system/bin/sh: - : unknown option`.

## Changes

| File | Change | Notes |
|------|--------|-------|
| `modules/system_monitor.py` | modified | Prioritized `/system/bin/reboot` / `/system/bin/reboot -p` and `su -c` fallbacks over `tsu -c` |
| `tests/test_telegram_power_actions.py` | modified | Verified `/system/bin/reboot -p` -> `su -c '/system/bin/reboot -p'` fallback and `/system/bin/reboot` priority |

## Diff Highlights

```python
    if action == "shutdown":
        env_cmd = os.environ.get("SYSTEM_SHUTDOWN_CMD", "").strip()
        candidates = (
            [env_cmd]
            if env_cmd
            else [
                "/system/bin/reboot -p",
                "su -c '/system/bin/reboot -p'",
                "/system/bin/su -c '/system/bin/reboot -p'",
                "su -c 'svc power shutdown'",
                "/system/bin/su -c 'svc power shutdown'",
            ]
        )
    elif action == "restart":
        env_cmd = os.environ.get("SYSTEM_RESTART_CMD", "").strip()
        candidates = (
            [env_cmd]
            if env_cmd
            else [
                "/system/bin/reboot",
                "su -c '/system/bin/reboot'",
                "/system/bin/su -c '/system/bin/reboot'",
                "su -c 'svc power reboot'",
                "/system/bin/su -c 'svc power reboot'",
            ]
        )
```

## Tests Added or Updated

- `tests/test_telegram_power_actions.py::TestTelegramPowerActions::test_execute_power_command_fallback_and_telegram_actions_tab_docs` — verifies `/system/bin/reboot -p` -> `su -c '/system/bin/reboot -p'` fallback and `/system/bin/reboot` priority.

## Local Verification

- Commands run: `C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_telegram_power_actions tests.test_system_monitor -v` → **11/11 passed** (`OK`).

## Deviations from Assessment

- Used `/system/bin/reboot` (and `/system/bin/reboot -p`) as the primary commands based on direct device verification that `/system/bin/reboot` works on the host, with `su -c` / `svc power` as fallbacks.

## Follow-ups

- Re-test **Device Restart** / **Device Shut Down** via Telegram on the device.
