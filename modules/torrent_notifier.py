"""Background monitor and Telegram notifier for completed torrent downloads."""

import logging
import re
import threading

logger = logging.getLogger(__name__)

_SIZE_TEXT_PATTERN = re.compile(r"^\s*([\d.]+)\s*([kmgt]?i?b)\s*$", re.IGNORECASE)

_state_lock = threading.Lock()
_notified_keys = set()
_baseline_initialized = False

_monitor_lock = threading.Lock()
_monitor_thread = None
_stop_event = threading.Event()


def format_human_size(size_value):
    """Format a byte count or Transmission size string into human-readable units."""
    if size_value is None:
        return "Unknown"

    if isinstance(size_value, (int, float)) and not isinstance(size_value, bool):
        num = float(size_value)
        if num < 0:
            return "Unknown"
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if num < 1024.0 or unit == "TB":
                if unit == "B":
                    return f"{int(num)} B"
                return f"{num:.2f} {unit}"
            num /= 1024.0

    text = str(size_value).strip()
    if not text or text.lower() in ("none", "unknown", "n/a"):
        return "Unknown"

    match = _SIZE_TEXT_PATTERN.match(text)
    if match:
        amount, unit = match.groups()
        normalized_unit = unit.upper().replace("IB", "B")
        return f"{amount} {normalized_unit}"

    try:
        return format_human_size(float(text))
    except ValueError:
        return text


def format_completion_message(name, size_text):
    """Build the Telegram completion notification message."""
    clean_name = (name or "Unknown Torrent").strip()
    human_size = format_human_size(size_text)
    return (
        "✅ *Download Completed*\n"
        f"• *File:* `{clean_name}`\n"
        f"• *Size:* `{human_size}`"
    )


def reset_notifier_state():
    """Reset in-memory baseline and notified torrent tracking (for tests)."""
    global _baseline_initialized
    with _state_lock:
        _notified_keys.clear()
        _baseline_initialized = False


def check_and_notify_completed_torrents(fetch_torrents_fn, send_fn):
    """Poll torrents once and send notifications for newly completed downloads.

    Returns the number of notifications dispatched during this cycle.
    """
    global _baseline_initialized
    try:
        items = fetch_torrents_fn() or []
    except Exception:
        logger.exception("Failed to query torrents for completion notification.")
        return 0

    completed = [
        item for item in items if str(item.get("done", "")).strip() == "100%"
    ]

    with _state_lock:
        if not _baseline_initialized:
            for item in completed:
                key = (
                    str(item.get("id", "")).strip(),
                    str(item.get("name", "")).strip(),
                )
                _notified_keys.add(key)
            _baseline_initialized = True
            return 0

        pending = []
        for item in completed:
            key = (
                str(item.get("id", "")).strip(),
                str(item.get("name", "")).strip(),
            )
            if key not in _notified_keys:
                _notified_keys.add(key)
                pending.append(item)

    sent_count = 0
    for item in pending:
        message = format_completion_message(item.get("name"), item.get("have"))
        try:
            send_fn(message)
            sent_count += 1
        except Exception:
            logger.exception(
                "Failed to send Telegram completion notification for torrent '%s'.",
                item.get("name", "Unknown"),
            )
    return sent_count


def _run_monitor_loop(fetch_torrents_fn, send_fn, poll_interval_seconds, stop_event):
    """Run periodic completion checks until ``stop_event`` is set."""
    check_and_notify_completed_torrents(fetch_torrents_fn, send_fn)
    while not stop_event.wait(poll_interval_seconds):
        check_and_notify_completed_torrents(fetch_torrents_fn, send_fn)


def start_torrent_monitor(fetch_torrents_fn, send_fn, poll_interval_seconds=15):
    """Start the single-instance daemon thread monitoring torrent completions."""
    if not callable(fetch_torrents_fn) or not callable(send_fn):
        raise ValueError("fetch_torrents_fn and send_fn must be callable")
    if poll_interval_seconds is None or poll_interval_seconds <= 0:
        raise ValueError("poll_interval_seconds must be greater than 0")

    global _monitor_thread, _stop_event
    with _monitor_lock:
        if _monitor_thread is not None and _monitor_thread.is_alive():
            return False

        _stop_event = threading.Event()
        _monitor_thread = threading.Thread(
            target=_run_monitor_loop,
            args=(fetch_torrents_fn, send_fn, poll_interval_seconds, _stop_event),
            name="torrent-completion-notifier",
            daemon=True,
        )
        _monitor_thread.start()
        return True


def stop_torrent_monitor(timeout=2.0):
    """Signal the torrent completion monitor thread to stop and join it."""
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
