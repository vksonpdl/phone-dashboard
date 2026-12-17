# Quickstart Validation Guide: Remove Fixed Fund-Type & Startup Migration

**Feature**: `014-remove-fixed-fund-type` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Unit Tests**: `python -m unittest discover -s tests` (verifying `tests/test_migrations.py` and `tests/test_financial_status.py`).
2. **Startup Migration Verification**:
   - Start `app.py` against a PostgreSQL DB containing `Fixed` records → verify all `Fixed` records are now `Emergency Fund`, `Fixed` is gone from `type_of_fund`, and `GET /api/v1/financial-status/lookups` returns 5 fund types.
   - Start `app.py` without `SPRING_DATASOURCE_SAVIGS_URL` set → verify startup succeeds cleanly.
3. **Documentation Synchronization**: Confirm `docs/features.md`, `docs/api.md`, and `docs/contributing.md` reflect 5 fund types and `migrations/`.
