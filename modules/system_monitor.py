"""Background system monitoring for temperature (>=45C) and CPU/RAM (>80% WARN, >93% ERROR)."""

import logging
import os
import shlex
import subprocess
import threading

from modules.battery_monitor import dispatch_alert
from modules.system_info import get_battery, get_cpu_percent, get_ram

logger = logging.getLogger(__name__)

_state_lock = threading.Lock()
_resource_warn_sent = False

_monitor_lock = threading.Lock()
_monitor_thread = None
_stop_event = threading.Event()


def reset_system_monitor_state():
    """Reset in-memory warning hysteresis state (for tests)."""
    global _resource_warn_sent
    with _state_lock:
        _resource_warn_sent = False


def _to_float(value):
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text or text.upper() in ("N/A", "UNKNOWN", "NONE"):
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _parse_ps_output(stdout, limit=3):
    entries = []
    lines = (stdout or "").splitlines()
    for line in lines[1:]:
        parts = line.split()
        if len(parts) < 3:
            continue
        try:
            mem = float(parts[-1])
            cpu = float(parts[-2])
        except ValueError:
            continue
        name = " ".join(parts[:-2]).strip() or "unknown"
        entries.append((max(cpu, mem), cpu, mem, name))

    entries.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
    return [
        f"{name} (CPU {cpu:.1f}%, MEM {mem:.1f}%)"
        for _, cpu, mem, name in entries[:limit]
    ]


def get_top_offenders(limit=3):
    """Return top 1-3 CPU/Memory consuming processes via `ps`, or [] if unavailable."""
    commands = (
        ["ps", "-eo", "comm,pcpu,pmem", "--sort=-pcpu"],
        ["ps", "-eo", "comm,pcpu,pmem"],
    )
    for cmd in commands:
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
            if proc.returncode == 0 and proc.stdout:
                parsed = _parse_ps_output(proc.stdout, limit=limit)
                if parsed:
                    return parsed
        except Exception:
            logger.debug("Process inspection command failed: %s", cmd, exc_info=True)
    return []


def _format_top_offenders(top_offenders_fn):
    try:
        offenders = top_offenders_fn(3) or []
    except Exception:
        logger.debug("Failed to collect top offending processes.", exc_info=True)
        offenders = []
    if not offenders:
        return "Top offenders: unavailable"
    return "Top offenders: " + "; ".join(offenders[:3])


def execute_power_command(action):
    """Execute a system power command ('shutdown' or 'restart') and return (ok, detail)."""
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
    else:
        return False, f"Unsupported power action: {action}"

    last_error = "No power command executed."
    for cmd_str in candidates:
        try:
            proc = subprocess.run(
                shlex.split(cmd_str),
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if proc.returncode == 0:
                logger.info("Power command '%s' succeeded via: %s", action, cmd_str)
                return True, "OK"
            err_out = (proc.stderr or proc.stdout or "").strip()
            last_error = f"Command '{cmd_str}' exited with code {proc.returncode}" + (
                f": {err_out}" if err_out else ""
            )
            logger.warning("Power command '%s' failed: %s", action, last_error)
        except Exception as exc:
            last_error = f"Command '{cmd_str}' failed: {exc}"
            logger.exception("Failed to execute power command '%s' (%s).", action, cmd_str)
    return False, last_error


def execute_device_restart():
    """Execute the configured device restart command gracefully."""
    execute_power_command("restart")


def check_temperature_and_alert(
    get_battery_fn=None,
    dispatch_fn=None,
    restart_fn=None,
    temp_threshold=None,
):
    """Trigger ERROR alert and mandatory restart when temp_c >= 45°C."""
    battery_reader = get_battery_fn or get_battery
    dispatcher = dispatch_fn or dispatch_alert
    restart = restart_fn or execute_device_restart
    threshold = float(
        temp_threshold
        if temp_threshold is not None
        else os.environ.get("TEMP_SHUTDOWN_THRESHOLD_C", 45)
    )

    try:
        info = battery_reader() or {}
    except Exception:
        logger.exception("Failed to read battery temperature telemetry.")
        return None

    temp_c = _to_float(info.get("temp_c"))
    if temp_c is None or temp_c < threshold:
        return None

    msg = (
        f"High temperature threshold reached: {temp_c:.1f}°C "
        f"(limit {threshold:g}°C). Device is restarting due to high temperature."
    )
    try:
        dispatcher("ERROR", msg)
    except Exception:
        logger.exception("Alert dispatch failed before mandatory thermal restart.")
    finally:
        restart()
    return "ERROR"


def check_cpu_ram_and_alert(
    get_cpu_fn=None,
    get_ram_fn=None,
    dispatch_fn=None,
    restart_fn=None,
    top_offenders_fn=None,
    warn_threshold=None,
    error_threshold=None,
):
    """Trigger WARN (>80%) or ERROR + mandatory restart (>93%) for CPU/RAM usage."""
    global _resource_warn_sent

    cpu_reader = get_cpu_fn or get_cpu_percent
    ram_reader = get_ram_fn or get_ram
    dispatcher = dispatch_fn or dispatch_alert
    restart = restart_fn or execute_device_restart
    offenders_reader = top_offenders_fn or get_top_offenders

    warn_limit = float(
        warn_threshold
        if warn_threshold is not None
        else os.environ.get("RESOURCE_WARN_THRESHOLD", 80)
    )
    error_limit = float(
        error_threshold
        if error_threshold is not None
        else os.environ.get("RESOURCE_ERROR_THRESHOLD", 93)
    )

    metrics = {}
    try:
        cpu_pct = _to_float(cpu_reader())
        if cpu_pct is not None:
            metrics["CPU"] = cpu_pct
    except Exception:
        logger.exception("Failed to read CPU usage.")

    try:
        ram_info = ram_reader() or {}
        ram_pct = _to_float(ram_info.get("percent"))
        if ram_pct is not None:
            metrics["RAM"] = ram_pct
    except Exception:
        logger.exception("Failed to read RAM usage.")

    if not metrics:
        return None

    critical = [(name, val) for name, val in metrics.items() if val > error_limit]
    if critical:
        details = ", ".join(f"{name}: {val:.1f}%" for name, val in critical)
        offender_summary = _format_top_offenders(offenders_reader)
        msg = (
            f"Critical CPU/Memory threshold exceeded ({details}; limit > {error_limit:g}%). "
            f"{offender_summary}. System is restarting due to critical CPU/Memory usage."
        )
        try:
            dispatcher("ERROR", msg)
        except Exception:
            logger.exception("Alert dispatch failed before mandatory CPU/Memory restart.")
        finally:
            restart()
        return "ERROR"

    warning = [(name, val) for name, val in metrics.items() if val > warn_limit]
    if warning:
        with _state_lock:
            if _resource_warn_sent:
                return None
            _resource_warn_sent = True

        details = ", ".join(f"{name}: {val:.1f}%" for name, val in warning)
        offender_summary = _format_top_offenders(offenders_reader)
        msg = (
            f"High CPU/Memory usage warning ({details}; threshold > {warn_limit:g}%). "
            f"{offender_summary}. System will be automatically restarted if usage exceeds {error_limit:g}%."
        )
        dispatcher("WARN", msg)
        return "WARN"

    with _state_lock:
        _resource_warn_sent = False
    return None


def _run_monitor_loop(poll_interval_seconds, stop_event):
    while not stop_event.wait(poll_interval_seconds):
        check_temperature_and_alert()
        check_cpu_ram_and_alert()


def start_system_monitor(poll_interval_seconds=None):
    """Start the single-instance daemon thread monitoring temperature, CPU, and RAM."""
    interval = float(
        poll_interval_seconds
        if poll_interval_seconds is not None
        else os.environ.get("SYSTEM_POLL_INTERVAL_SECONDS", 60)
    )
    if interval <= 0:
        raise ValueError("poll_interval_seconds must be greater than 0")

    global _monitor_thread, _stop_event
    with _monitor_lock:
        if _monitor_thread is not None and _monitor_thread.is_alive():
            return False

        _stop_event = threading.Event()
        _monitor_thread = threading.Thread(
            target=_run_monitor_loop,
            args=(interval, _stop_event),
            name="system-monitor",
            daemon=True,
        )
        _monitor_thread.start()
        return True


def stop_system_monitor(timeout=2.0):
    """Signal the system monitor thread to stop and join it."""
    global _monitor_thread
    with _monitor_lock:
        thread = _monitor_thread
        if thread is None:
            return
        _stop_event.set()

    if thread.is_alive():
        thread.join(timeout=timeout)

    with _monitor_lock:
        if _monitor_thread is thread and not thread.is_alive():
            _monitor_thread = None
