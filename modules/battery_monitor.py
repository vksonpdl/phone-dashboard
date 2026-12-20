"""Background battery monitoring and fault-isolated dual-channel alerting."""

import json
import logging
import os
import shlex
import subprocess
import threading
import urllib.request

from modules.system_info import get_battery

logger = logging.getLogger(__name__)

_state_lock = threading.Lock()
_warn_sent = False

_monitor_lock = threading.Lock()
_monitor_thread = None
_stop_event = threading.Event()


def reset_battery_monitor_state():
    """Reset in-memory hysteresis state (for tests)."""
    global _warn_sent
    with _state_lock:
        _warn_sent = False


def _persist_alert_via_api(alert_type, alert_message):
    """Persist an alert record via POST /api/v1/alerts using stdlib urllib."""
    url = os.environ.get("ALERTS_API_URL", "http://127.0.0.1:8080/api/v1/alerts")
    body = json.dumps(
        {"alert_type": alert_type, "alert_message": alert_message}
    ).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    api_key = (os.environ.get("API_KEY") or "").strip()
    if api_key:
        headers["X-API-Key"] = api_key

    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        resp.read()


def _send_telegram_alert(alert_type, alert_message):
    """Send an alert notification to ALLOWED_USER_ID when TELGRAM_BOT_ENABLE is true."""
    import modules.telegram_bot as tg

    if not tg.is_bot_enabled():
        return False
    if tg.bot is None or tg.ALLOWED_USER_ID is None:
        logger.warning("Telegram bot is enabled but bot/ALLOWED_USER_ID is not initialized.")
        return False

    tg.bot.send_message(tg.ALLOWED_USER_ID, f"[{alert_type}] {alert_message}")
    return True


def dispatch_alert(alert_type, alert_message, persist_fn=None, notify_fn=None):
    """Execute DB persistence and Telegram notification independently with fault isolation."""
    persist = persist_fn or _persist_alert_via_api
    notify = notify_fn or _send_telegram_alert

    persisted = False
    notified = False

    try:
        persist(alert_type, alert_message)
        persisted = True
    except Exception:
        logger.exception("Failed to persist %s alert via POST /api/v1/alerts.", alert_type)

    try:
        result = notify(alert_type, alert_message)
        notified = bool(result) if result is not None else True
    except Exception:
        logger.exception("Failed to send Telegram notification for %s alert.", alert_type)

    return {"persisted": persisted, "notified": notified}


def execute_device_shutdown():
    """Execute the configured device shutdown command gracefully."""
    cmd_str = os.environ.get("BATTERY_SHUTDOWN_CMD", "su -c 'reboot -p'")
    try:
        subprocess.run(shlex.split(cmd_str), check=False, timeout=10)
    except Exception:
        logger.exception("Failed to execute device shutdown command.")


def _parse_battery_level(raw_level):
    try:
        level = int(str(raw_level).strip())
    except (TypeError, ValueError):
        return None
    if 0 <= level <= 100:
        return level
    return None


def check_battery_and_alert(
    get_battery_fn=None,
    dispatch_fn=None,
    shutdown_fn=None,
    warn_threshold=None,
    shutdown_threshold=None,
):
    """Evaluate battery telemetry and trigger WARN (<35%) or ERROR + shutdown (<25%)."""
    global _warn_sent

    battery_reader = get_battery_fn or get_battery
    dispatcher = dispatch_fn or dispatch_alert
    shutdown = shutdown_fn or execute_device_shutdown

    warn_limit = int(
        warn_threshold
        if warn_threshold is not None
        else os.environ.get("BATTERY_WARN_THRESHOLD", 35)
    )
    shutdown_limit = int(
        shutdown_threshold
        if shutdown_threshold is not None
        else os.environ.get("BATTERY_SHUTDOWN_THRESHOLD", 25)
    )

    try:
        info = battery_reader() or {}
    except Exception:
        logger.exception("Failed to read battery telemetry.")
        return None

    status = str(info.get("status", "Unknown")).strip()
    is_charging = bool(info.get("is_charging")) or status == "Charging"
    level = _parse_battery_level(info.get("level"))

    if status == "Unknown" or level is None:
        return None

    if is_charging:
        with _state_lock:
            _warn_sent = False
        return None

    if level < shutdown_limit:
        msg = (
            f"Device is shutting down due to low battery ({level}%) "
            "to prevent battery drain."
        )
        try:
            dispatcher("ERROR", msg)
        except Exception:
            logger.exception("Alert dispatch failed before mandatory battery shutdown.")
        finally:
            shutdown()
        return "ERROR"

    if level < warn_limit:
        with _state_lock:
            if _warn_sent:
                return None
            _warn_sent = True

        msg = (
            f"Low battery warning: current battery level is {level}%. "
            f"The device will be switched off automatically if the battery level reaches {shutdown_limit}%."
        )
        dispatcher("WARN", msg)
        return "WARN"

    with _state_lock:
        _warn_sent = False
    return None


def _run_monitor_loop(poll_interval_seconds, stop_event):
    while not stop_event.wait(poll_interval_seconds):
        check_battery_and_alert()


def start_battery_monitor(poll_interval_seconds=None):
    """Start the single-instance daemon thread monitoring battery levels."""
    interval = float(
        poll_interval_seconds
        if poll_interval_seconds is not None
        else os.environ.get("BATTERY_POLL_INTERVAL_SECONDS", 60)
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
            name="battery-monitor",
            daemon=True,
        )
        _monitor_thread.start()
        return True


def stop_battery_monitor(timeout=2.0):
    """Signal the battery monitor thread to stop and join it."""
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
