# Bug Verification: Telegram Power Action Fails With `/system/bin/sh: - : unknown option`

- **Slug**: telegram-power-action-error
- **Tested**: 2026-12-21T19:16:40+05:30
- **Assessment**: [assessment.md](./assessment.md)
- **Fix**: [fix.md](./fix.md)
- **Result**: partial

## Summary

All 11 automated tests across `tests.test_telegram_power_actions` and `tests.test_system_monitor` pass after updating `execute_power_command()` to prioritize `/system/bin/reboot` and `/system/bin/reboot -p` (with `su -c` / `svc power` fallbacks) instead of `tsu -c`. Result is marked `partial` because live end-to-end reboot/shutdown execution on the Termux/Android device was not triggered from this Windows environment.

## Checks Performed

| Check | Command / Action | Result | Notes |
|-------|------------------|--------|-------|
| Reproduction (live device reboot/shutdown) | Confirm **Device Restart** / **Device Shut Down** via Telegram on Termux/Android host | skipped | Destructive device power-off/reboot on target Android hardware; mocked in unit tests |
| New / updated tests | `C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_telegram_power_actions -v` | pass (4/4) | Verifies `/system/bin/reboot -p` -> `su -c '/system/bin/reboot -p'` fallback, `/system/bin/reboot` priority, two-step confirmation, auth, and error reporting |
| Regression suite | `C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_system_monitor -v` | pass (7/7) | Verifies `execute_device_restart()` and system monitoring alerts have no regressions |
| Lint / type-check | N/A | skipped | Not configured in repository |

## Output Excerpts

```text
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_telegram_power_actions tests.test_system_monitor -v
...
Ran 11 tests in 0.020s

OK
```

## Residual Risks

- Live `/system/bin/reboot` and `/system/bin/reboot -p` execution from the Flask/Telegram process user on the Termux/Android host should be confirmed once on the device to verify permissions without `su` vs. with `su -c` fallback.

## Recommendation

Deploy the updated `modules/system_monitor.py` to the Termux/Android host and trigger **Device Restart** once in Telegram to confirm the live reboot completes cleanly, then close `telegram-power-action-error`.
