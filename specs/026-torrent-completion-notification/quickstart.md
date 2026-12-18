# Quickstart: Torrent Completion Telegram Notification

## Prerequisites
- `BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, and `TRANSMISSION_REMOTE` configured in `.env` (or environment variables).
- `TELGRAM_BOT_ENABLE` not set to `false`.

## Running the Application
Start the application normally:
```powershell
python app.py
```
When a new torrent reaches `100%` completion in Transmission, the monitor sends a Telegram message to `ALLOWED_USER_ID` containing `"Download Completed"`, the torrent name, and its human-readable size.

## Verifying with Unit Tests
Run the unit test suite:
```powershell
python -m unittest tests.test_torrent_notifier -v
```
