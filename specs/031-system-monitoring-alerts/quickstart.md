# Quickstart: System Monitoring Alerts & Configured Rules Summary

## Browser Verification
1. Open `http://localhost:8080/` and click the **Alerts** tab.
2. Verify the **Configured Alert Rules** summary appears above **System & Application Alerts** with all 6 rules and styled `WARN`/`ERROR` badges.
3. Toggle Dark/Light mode and confirm both cards adapt cleanly.

## Unit Tests
```powershell
python -m unittest tests.test_system_monitor tests.test_alerts -v
```
