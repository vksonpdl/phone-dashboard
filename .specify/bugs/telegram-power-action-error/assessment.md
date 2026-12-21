# Bug Assessment: Telegram Power Action Fails With `/system/bin/sh: - : unknown option`

- **Slug**: telegram-power-action-error
- **Created**: 2026-12-21T19:12:30+05:30
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: high

## Report (verbatim or summarized)

> getting the below Error while retstarting or Shutting down the Device with the Telegram action(which was implemented as part of 048-telegram-power-actions)
>
> `Command 'tsu -c 'reboot'' exited with code 1: /system/bin/sh: /system/bin/sh: - : unknown option`

## Symptom

When confirming **Device Restart** or **Device Shut Down** via the Telegram bot on the rooted Termux/Android host, the power command fails with exit code 1 (`Command 'tsu -c 'reboot'' exited with code 1: /system/bin/sh: /system/bin/sh: - : unknown option`), leaving the device running instead of restarting or shutting down.

## Reproduction

1. On the Termux/Android host running Patoli MotoHub, send `/restart` (or tap **Device Restart**) or `/shutdown` (**Device Shut Down**) in Telegram.
2. Tap **Confirm** on the inline confirmation prompt.
3. Observe `execute_power_command()` in `modules/system_monitor.py` running `tsu -c 'svc power reboot'` and falling back to `tsu -c 'reboot'`, both failing with `/system/bin/sh: - : unknown option`.

## Suspected Code Paths

- `modules/system_monitor.py:92-127` (`execute_power_command`) — defaults to `["tsu -c 'svc power shutdown'", "tsu -c 'reboot -p'"]` and `["tsu -c 'svc power reboot'", "tsu -c 'reboot'"]`.

## Root Cause Hypothesis

On Termux, `tsu` is a shell wrapper around Android's `su` that passes `-` (a login-shell flag) to `/system/bin/sh` (`mksh`), which does not accept `-` as an option alongside `-c`, causing `/system/bin/sh: - : unknown option` and exit code `1`. Calling Android's `su -c "<cmd>"` (or `/system/bin/su -c "<cmd>"` / `tsu` with `su` fallback) executes the Android `svc power` / `reboot` binaries directly in root `mksh` without `tsu`'s `-` wrapper argument. Confidence: **high**.

## Proposed Remediation

**Preferred**: Update `execute_power_command(action)` in `modules/system_monitor.py` so the default candidate command list prioritizes `su -c 'svc power shutdown'` / `su -c 'reboot -p'` (for shutdown) and `su -c 'svc power reboot'` / `su -c 'reboot'` (for restart), before or instead of `tsu -c ...` (while still honoring `SYSTEM_SHUTDOWN_CMD` / `SYSTEM_RESTART_CMD` overrides if explicitly set in `.env`).

**Alternatives**:
- Pipe the command into `tsu` stdin instead of `-c`, though `su -c` is simpler, standard on Android, and avoids `tsu` environment wrapper quirks.

**Files likely to change**:
- `modules/system_monitor.py`
- `tests/test_telegram_power_actions.py`

**Tests to add or update**:
- Verify `execute_power_command("shutdown")` and `execute_power_command("restart")` invoke `su -c 'svc power ...'` / `su -c 'reboot...'` cleanly and fall back across candidates when earlier candidates fail.

## Risks & Considerations

- If the host's `su` binary is not in Termux's `$PATH` (e.g., only `/system/bin/su` or `/sbin/su` exists), including `su -c ...` and `/system/bin/su -c ...` or checking `shutil.which` ensures reliable resolution.
- `SYSTEM_RESTART_CMD` / `SYSTEM_SHUTDOWN_CMD` environment overrides remain supported if set.
