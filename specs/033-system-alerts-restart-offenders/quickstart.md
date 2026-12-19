# Quickstart: System Alerts Top-Offender Detection & Auto-Restart

## Browser Verification
1. Open `http://localhost:8080/` -> **Alerts** tab.
2. Verify **Configured Alert Rules** displays `> 93%` and `Auto-Restart` for `CPU / Memory Critical`, `Auto-Restart` for `High Temperature`, and the `93%` auto-restart warning text for `CPU / Memory Warning`.

## Unit Tests
```powershell
python -m unittest tests.test_system_monitor tests.test_alerts -v
```
