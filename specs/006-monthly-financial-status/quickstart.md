# Quickstart Validation Guide: Monthly Financial Status Tracker API

**Feature**: `006-monthly-financial-status` | **Date**: 2026-12-17

## Prerequisites

- Python 3.x with `flask`, `pyTelegramBotAPI`, and `psycopg[binary]` installed
- Running PostgreSQL instance
- Environment variables set:
  - `SPRING_DATASOURCE_SAVIGS_URL` (e.g., `jdbc:postgresql://localhost:5432/phone_dashboard` or `postgresql://localhost:5432/phone_dashboard`)
  - `SPRING_DATASOURCE_USERNAME`
  - `SPRING_DATASOURCE_PASSWORD`
  - Plus existing `telegram_bot.py` env vars (`BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`) when running `app.py`

## Validation Scenarios

1. **Automated Unit Tests**:
   - Run `python -m unittest discover -s tests` (mocking DB connections for unit tests in `tests/test_financial_status.py`).
   - Verify batch `POST` validation, atomic rollback on conflict, `GET` filtering, `PUT` timestamp preservation, `DELETE`, and `503` fallback when DB is unreachable.
2. **End-to-End API Smoke Check** (against a live PostgreSQL database):
   - `GET /api/v1/financial-status/lookups` → confirms 6 fund types and 12 asset classes seeded.
   - `POST /api/v1/financial-status` with a 2-item JSON array (positive + negative `financialStatus`) → `201 Created`.
   - `POST /api/v1/financial-status` with a duplicate item → `409 Conflict` and zero partial inserts.
   - `GET /api/v1/financial-status?yearMonth=2026-12` → returns created items.
   - `PUT /api/v1/financial-status/1` → `200 OK` with updated balance and refreshed `lastUpdatedTime`.
   - `DELETE /api/v1/financial-status/1` → `200 OK`, followed by `GET /api/v1/financial-status/1` → `404 Not Found`.
3. **Documentation Synchronization Check**:
   - Confirm `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md` are updated per Constitution Principle VI.
