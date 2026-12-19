# Quickstart: System Overview Storage & CPU Cards

## Browser Verification
1. Open `http://localhost:8080/` (**System Overview** tab).
2. Confirm **System Data** is absent and **Internal Storage** + **CPU Usage** cards render with the same gauge style as **Memory (RAM)**.
3. Toggle Dark Mode / Light Mode and verify both cards adapt cleanly.

## Unit Tests
```powershell
python -m unittest tests.test_system_info -v
```
