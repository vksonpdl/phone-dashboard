# Data Model: Torrent Completion Telegram Notification

This feature uses in-memory runtime state only (no database tables).

## Runtime Entities

### `TorrentCompletionEvent`
Derived from `modules.torrents.parse_torrent_list()` items where `done == "100%"`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `str` | Transmission torrent ID (e.g., `"1"`). |
| `name` | `str` | Torrent / file display name. |
| `size` | `str` | Human-readable file size (e.g., `"1.45 GB"`, `"420.5 MB"`, or `"Unknown"`). |
| `status` | `str` | Completion status label (`"Download Completed"`). |

### `NotifierState` (in-memory, `modules/torrent_notifier.py`)
| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `_notified_keys` | `set[tuple[str, str]]` | `set()` | `(id, name)` pairs already baselined or notified. |
| `_baseline_initialized` | `bool` | `False` | `True` after initial startup poll records pre-existing completed torrents. |
| `_monitor_lock` | `threading.Lock` | Lock | Prevents duplicate monitor threads. |
| `_monitor_thread` | `threading.Thread \| None` | `None` | Daemon thread polling for newly completed torrents. |
| `_stop_event` | `threading.Event` | unset | Signal for clean shutdown and unit testing. |
