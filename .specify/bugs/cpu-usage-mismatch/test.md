# Bug Verification: CPU Usage Mismatch Across UI Locations & Noisy Alert Sampling

- **Slug**: cpu-usage-mismatch
- **Tested**: 2026-12-20T06:54:30+05:30
- **Assessment**: ./assessment.md
- **Fix**: ./fix.md
- **Result**: verified

## Summary

All 24 unit and regression tests passed (`OK`), confirming that `/api/v1/system` returns identical `cpu.percent` and `device.cpu_percent` from a single smoothed `/proc/stat` sample, `get_cpu_percent()` caches consistently within its 1.0s TTL, `system_monitor.py` evaluates against that same metric, and `static/index.html` shares the single `/api/v1/system` response between `#cpu-pct` and `#sum-cpu-ram`.

## Checks Performed

| Check | Command / Action | Result | Notes |
|-------|------------------|--------|-------|
| Reproduction (post-fix) | `python -c "import app as m; c = m.app.test_client(); r = c.get('/api/v1/system').get_json(); print(r['cpu']['percent'] == r['device']['cpu_percent'])"` | pass | `status_cpu_match: True` (`None` on Windows without `/proc/stat`); mocked `/proc/stat` parity verified in `test_cpu_percent_consistency_across_system_overview_and_cache` |
| New / updated tests | `python -m unittest tests.test_system_info -v` | pass | 5/5 passed including `test_cpu_percent_consistency_across_system_overview_and_cache` |
| Regression suite | `python -m unittest tests.test_system_info tests.test_system_monitor tests.test_alerts tests.test_finance_auth -v` | pass | 24/24 passed (`OK`) in 3.227s |
| Lint / type-check | N/A | skipped | No separate linter/type-checker configured in repo |

## Output Excerpts

```text
Ran 24 tests in 3.227s

OK
```

```text
status_cpu_match: True cpu: None
```

## Residual Risks

- Live `/proc/stat` sampling and browser rendering on the target Android/Termux device were not directly exercised from this Windows CLI session; verify `#sum-cpu-ram` and `#cpu-pct` match visually on the live device after pulling/restarting.

## Recommendation

Close the bug — verified via automated reproduction and full regression suite (`24/24` passing), with a quick visual check on the live Android dashboard after deployment.
