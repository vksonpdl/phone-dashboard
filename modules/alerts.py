"""PostgreSQL-backed Alerts Blueprint (/api/v1/alerts)."""

from functools import wraps
import hmac
import math
import os
import threading
from flask import Blueprint, jsonify, request, session

import modules.financial_status as fs

bp = Blueprint("alerts", __name__, url_prefix="/api/v1/alerts")

_ALLOWED_TYPES = ("INFO", "WARN", "ERROR")
_SORT_COLUMNS = {
    "created_at": "created_at",
    "alert_type": "alert_type",
    "alert_message": "alert_message",
}

_schema_lock = threading.Lock()
_schema_initialized = False


def _ensure_schema(conn):
    """Create the alerts table and index lazily once per process."""
    global _schema_initialized
    if _schema_initialized:
        return
    with _schema_lock:
        if _schema_initialized:
            return
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS alerts (
                    id BIGSERIAL PRIMARY KEY,
                    alert_type VARCHAR(10) NOT NULL CHECK (alert_type IN ('INFO', 'WARN', 'ERROR')),
                    alert_message TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_alerts_created_at
                ON alerts (created_at DESC)
                """
            )
        conn.commit()
        _schema_initialized = True


def _get_ready_connection():
    conn = fs._open_connection()
    try:
        _ensure_schema(conn)
    except Exception:
        conn.close()
        raise
    return conn


def _is_auth_configured():
    return bool(
        (os.environ.get("API_KEY") or "").strip()
        or (os.environ.get("ALLOWED_USER_EMAIL") or "").strip()
        or (os.environ.get("GOOGLE_CLIENT_ID") or "").strip()
    )


def _is_request_authorized():
    expected_api_key = (os.environ.get("API_KEY") or "").strip()
    provided_api_key = (request.headers.get("X-API-Key") or "").strip()
    if expected_api_key and provided_api_key and hmac.compare_digest(provided_api_key, expected_api_key):
        return True

    user_email = (session.get("user_email") or "").strip().lower()
    if user_email:
        allowed_email = (os.environ.get("ALLOWED_USER_EMAIL") or "").strip().lower()
        if not allowed_email or user_email == allowed_email:
            return True

    return not _is_auth_configured()


def require_alerts_auth(view_fn):
    """Enforce session or X-API-Key authentication when auth is configured."""

    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not _is_request_authorized():
            return jsonify({"error": "Authentication required"}), 401
        return view_fn(*args, **kwargs)

    return wrapped


def _serialize_alert(row):
    alert_id, alert_type, alert_message, created_at = row
    return {
        "id": int(alert_id),
        "alert_type": alert_type,
        "alert_message": alert_message,
        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else str(created_at),
    }


def _parse_positive_int(raw_value, field_name, default_value, max_value=None):
    if raw_value is None or str(raw_value).strip() == "":
        return default_value
    try:
        parsed = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise fs.ValidationError(f"{field_name} must be an integer") from exc
    if parsed < 1:
        raise fs.ValidationError(f"{field_name} must be at least 1")
    if max_value is not None and parsed > max_value:
        raise fs.ValidationError(f"{field_name} must be {max_value} or less")
    return parsed


@bp.errorhandler(fs.ValidationError)
def _handle_validation_error(err):
    return jsonify({"error": str(err)}), 400


@bp.errorhandler(fs.DatabaseUnavailableError)
def _handle_db_unavailable(err):
    return jsonify({"error": str(err)}), 503


@bp.get("")
@require_alerts_auth
def list_alerts():
    """Retrieve paginated, server-side sorted alerts."""
    sort_by_raw = (request.args.get("sort_by") or "created_at").strip().lower()
    if sort_by_raw not in _SORT_COLUMNS:
        raise fs.ValidationError("sort_by must be one of: created_at, alert_type, alert_message")

    sort_order_raw = (request.args.get("sort_order") or "desc").strip().lower()
    if sort_order_raw not in ("asc", "desc"):
        raise fs.ValidationError("sort_order must be 'asc' or 'desc'")

    page = _parse_positive_int(request.args.get("page"), "page", 1)
    raw_page_size = request.args.get("page_size")
    if raw_page_size is None:
        raw_page_size = request.args.get("limit")
    page_size = _parse_positive_int(raw_page_size, "page_size", 10, max_value=100)

    sort_col = _SORT_COLUMNS[sort_by_raw]
    sort_dir = "ASC" if sort_order_raw == "asc" else "DESC"
    offset = (page - 1) * page_size

    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM alerts")
            total_count = int(cur.fetchone()[0])

            cur.execute(
                f"""
                SELECT id, alert_type, alert_message, created_at
                FROM alerts
                ORDER BY {sort_col} {sort_dir}, id {sort_dir}
                LIMIT %s OFFSET %s
                """,
                (page_size, offset),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    total_pages = max(1, math.ceil(total_count / page_size)) if total_count > 0 else 1
    return jsonify(
        {
            "alerts": [_serialize_alert(r) for r in rows],
            "total_count": total_count,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }
    )


@bp.post("")
@require_alerts_auth
def create_alert():
    """Insert a new alert record."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise fs.ValidationError("Request body must be a JSON object")

    raw_type = payload.get("alert_type")
    if not isinstance(raw_type, str) or raw_type.strip().upper() not in _ALLOWED_TYPES:
        raise fs.ValidationError("alert_type must be one of: INFO, WARN, ERROR")
    alert_type = raw_type.strip().upper()

    alert_message = payload.get("alert_message")
    if not isinstance(alert_message, str) or not alert_message.strip():
        raise fs.ValidationError("alert_message must be a non-empty string")

    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO alerts (alert_type, alert_message)
                VALUES (%s, %s)
                RETURNING id, alert_type, alert_message, created_at
                """,
                (alert_type, alert_message),
            )
            row = cur.fetchone()
        conn.commit()
    finally:
        conn.close()

    return jsonify({"alert": _serialize_alert(row)}), 201


@bp.delete("/<int:alert_id>")
@require_alerts_auth
def delete_alert(alert_id):
    """Delete an individual alert by ID."""
    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM alerts WHERE id = %s RETURNING id", (alert_id,))
            row = cur.fetchone()
        conn.commit()
    finally:
        conn.close()

    if not row:
        return jsonify({"error": f"Alert with id {alert_id} not found"}), 404
    return jsonify({"deleted_id": int(row[0])}), 200


@bp.delete("")
@require_alerts_auth
def clear_alerts():
    """Delete all alerts from the table."""
    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM alerts")
            deleted_count = cur.rowcount if cur.rowcount is not None and cur.rowcount >= 0 else 0
        conn.commit()
    finally:
        conn.close()

    return jsonify({"deleted_count": int(deleted_count)}), 200
