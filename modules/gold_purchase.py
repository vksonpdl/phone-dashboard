import datetime
import logging
import threading
from flask import Blueprint, jsonify, request
from werkzeug.exceptions import HTTPException

import modules.financial_status as fs
from modules.auth import finance_auth_required

bp = Blueprint("gold_purchase", __name__, url_prefix="/api/v1/gold-purchase")
logger = logging.getLogger(__name__)

PURCHASE_MODES = ("CASH", "CREDIT CARD", "UPI-PhonePe", "UPI-Google Pay")
PAYMENT_STATUSES = ("Confirmed", "Pending", "In-Progress")

_schema_lock = threading.Lock()
_schema_initialized = False


@bp.before_request
@finance_auth_required
def _require_gold_auth():
    return None


def _ensure_schema(conn):
    global _schema_initialized
    if _schema_initialized:
        return
    with _schema_lock:
        if _schema_initialized:
            return
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS gold_scheme_summary (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    scheme_id VARCHAR(100) NOT NULL DEFAULT '',
                    store_location VARCHAR(200) NOT NULL DEFAULT '',
                    scheme_code VARCHAR(100) NOT NULL DEFAULT '',
                    start_date DATE,
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS gold_purchase_entries (
                    id BIGSERIAL PRIMARY KEY,
                    purchase_date DATE NOT NULL,
                    purchase_amount NUMERIC(12, 2) NOT NULL CHECK (purchase_amount > 0),
                    purchase_mode VARCHAR(30) NOT NULL CHECK (
                        purchase_mode IN ('CASH', 'CREDIT CARD', 'UPI-PhonePe', 'UPI-Google Pay')
                    ),
                    gold_rate NUMERIC(12, 2) NOT NULL CHECK (gold_rate > 0),
                    weight_grams NUMERIC(12, 4) NOT NULL CHECK (weight_grams > 0),
                    payment_status VARCHAR(20) NOT NULL CHECK (
                        payment_status IN ('Confirmed', 'Pending', 'In-Progress')
                    ),
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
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


@bp.errorhandler(fs.ValidationError)
def _handle_validation_error(err):
    return jsonify({"error": str(err)}), 400


@bp.errorhandler(fs.DatabaseUnavailableError)
def _handle_db_unavailable(err):
    return jsonify({"error": str(err)}), 503


@bp.errorhandler(HTTPException)
def _handle_http_exception(err):
    return jsonify({"error": err.description}), err.code


@bp.errorhandler(Exception)
def _handle_unexpected_error(err):
    logger.exception("Unhandled error in Gold Purchase API: %s", err)
    return jsonify({"error": "Internal server error"}), 500


def _parse_date(value, field_name, required=True):
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise fs.ValidationError(f"{field_name} is required (YYYY-MM-DD).")
        return None
    if isinstance(value, datetime.date) and not isinstance(value, datetime.datetime):
        return value
    text = str(value).strip()
    try:
        return datetime.date.fromisoformat(text)
    except ValueError as exc:
        raise fs.ValidationError(f"{field_name} must be a valid YYYY-MM-DD date.") from exc


def _parse_positive_float(value, field_name, precision=2):
    if value is None or value == "" or isinstance(value, bool):
        raise fs.ValidationError(f"{field_name} must be a positive number.")
    try:
        num = round(float(value), precision)
    except (TypeError, ValueError) as exc:
        raise fs.ValidationError(f"{field_name} must be numeric.") from exc
    if num <= 0:
        raise fs.ValidationError(f"{field_name} must be greater than 0.")
    return num


def _validate_scheme_payload(data):
    if not isinstance(data, dict):
        raise fs.ValidationError("Request body must be a JSON object.")
    scheme_id = str(data.get("schemeId") or "").strip()
    store_location = str(data.get("storeLocation") or "").strip()
    scheme_code = str(data.get("schemeCode") or "").strip()
    if not scheme_id:
        raise fs.ValidationError("schemeId must be a non-empty string.")
    if not store_location:
        raise fs.ValidationError("storeLocation must be a non-empty string.")
    if not scheme_code:
        raise fs.ValidationError("schemeCode must be a non-empty string.")
    start_date = _parse_date(data.get("startDate"), "startDate", required=True)
    return scheme_id, store_location, scheme_code, start_date


def _validate_entry_payload(data):
    if not isinstance(data, dict):
        raise fs.ValidationError("Request body must be a JSON object.")
    purchase_date = _parse_date(data.get("purchaseDate"), "purchaseDate", required=True)
    purchase_amount = _parse_positive_float(data.get("purchaseAmount"), "purchaseAmount", 2)
    gold_rate = _parse_positive_float(data.get("goldRate"), "goldRate", 2)

    purchase_mode = str(data.get("purchaseMode") or "").strip()
    if purchase_mode not in PURCHASE_MODES:
        raise fs.ValidationError(
            f"purchaseMode must be one of: {', '.join(PURCHASE_MODES)}."
        )

    payment_status = str(data.get("paymentStatus") or "").strip()
    if payment_status not in PAYMENT_STATUSES:
        raise fs.ValidationError(
            f"paymentStatus must be one of: {', '.join(PAYMENT_STATUSES)}."
        )

    # Authoritatively compute weight_grams on the server from validated positive amount and rate
    weight_grams = round(purchase_amount / gold_rate, 4)

    return (
        purchase_date,
        purchase_amount,
        purchase_mode,
        gold_rate,
        weight_grams,
        payment_status,
    )


def _serialize_scheme(row):
    if not row:
        return {
            "schemeId": "",
            "storeLocation": "",
            "schemeCode": "",
            "startDate": None,
            "updatedAt": None,
        }
    return {
        "schemeId": row[0],
        "storeLocation": row[1],
        "schemeCode": row[2],
        "startDate": row[3].isoformat() if row[3] else None,
        "updatedAt": row[4].isoformat() if hasattr(row[4], "isoformat") and row[4] else row[4],
    }


def _serialize_entry(row):
    return {
        "id": row[0],
        "purchaseDate": row[1].isoformat() if hasattr(row[1], "isoformat") else row[1],
        "purchaseAmount": float(row[2]),
        "purchaseMode": row[3],
        "goldRate": float(row[4]),
        "weightGrams": float(row[5]),
        "paymentStatus": row[6],
        "createdAt": row[7].isoformat() if hasattr(row[7], "isoformat") and row[7] else row[7],
        "updatedAt": row[8].isoformat() if hasattr(row[8], "isoformat") and row[8] else row[8],
    }


@bp.get("/scheme")
def get_scheme_summary():
    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT scheme_id, store_location, scheme_code, start_date, updated_at
                FROM gold_scheme_summary
                WHERE id = 1
                """
            )
            row = cur.fetchone()
        return jsonify(_serialize_scheme(row)), 200
    finally:
        conn.close()


@bp.put("/scheme")
def upsert_scheme_summary():
    data = request.get_json(silent=True)
    scheme_id, store_location, scheme_code, start_date = _validate_scheme_payload(data)
    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO gold_scheme_summary (
                        id, scheme_id, store_location, scheme_code, start_date, updated_at
                    )
                    VALUES (1, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                    ON CONFLICT (id) DO UPDATE SET
                        scheme_id = EXCLUDED.scheme_id,
                        store_location = EXCLUDED.store_location,
                        scheme_code = EXCLUDED.scheme_code,
                        start_date = EXCLUDED.start_date,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING scheme_id, store_location, scheme_code, start_date, updated_at
                    """,
                    (scheme_id, store_location, scheme_code, start_date),
                )
                row = cur.fetchone()
        return jsonify(_serialize_scheme(row)), 200
    finally:
        conn.close()


@bp.get("/entries")
def list_entries():
    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, purchase_date, purchase_amount, purchase_mode,
                       gold_rate, weight_grams, payment_status, created_at, updated_at
                FROM gold_purchase_entries
                ORDER BY purchase_date ASC, id ASC
                """
            )
            rows = cur.fetchall()
        items = [_serialize_entry(r) for r in rows]
        total_amount = round(sum(item["purchaseAmount"] for item in items), 2)
        total_weight = round(sum(item["weightGrams"] for item in items), 4)
        return (
            jsonify(
                {
                    "items": items,
                    "totals": {
                        "count": len(items),
                        "totalAmount": total_amount,
                        "totalWeightGrams": total_weight,
                    },
                }
            ),
            200,
        )
    finally:
        conn.close()


@bp.post("/entries")
def create_entry():
    data = request.get_json(silent=True)
    p_date, p_amt, p_mode, g_rate, w_grams, p_status = _validate_entry_payload(data)
    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO gold_purchase_entries (
                        purchase_date, purchase_amount, purchase_mode,
                        gold_rate, weight_grams, payment_status
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id, purchase_date, purchase_amount, purchase_mode,
                              gold_rate, weight_grams, payment_status, created_at, updated_at
                    """,
                    (p_date, p_amt, p_mode, g_rate, w_grams, p_status),
                )
                row = cur.fetchone()
        return jsonify(_serialize_entry(row)), 201
    finally:
        conn.close()


@bp.put("/entries/<int:entry_id>")
def update_entry(entry_id):
    data = request.get_json(silent=True)
    p_date, p_amt, p_mode, g_rate, w_grams, p_status = _validate_entry_payload(data)
    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE gold_purchase_entries
                    SET purchase_date = %s,
                        purchase_amount = %s,
                        purchase_mode = %s,
                        gold_rate = %s,
                        weight_grams = %s,
                        payment_status = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    RETURNING id, purchase_date, purchase_amount, purchase_mode,
                              gold_rate, weight_grams, payment_status, created_at, updated_at
                    """,
                    (p_date, p_amt, p_mode, g_rate, w_grams, p_status, entry_id),
                )
                row = cur.fetchone()
        if not row:
            return jsonify({"error": f"Gold purchase entry {entry_id} not found."}), 404
        return jsonify(_serialize_entry(row)), 200
    finally:
        conn.close()


@bp.delete("/entries/<int:entry_id>")
def delete_entry(entry_id):
    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM gold_purchase_entries WHERE id = %s RETURNING id",
                    (entry_id,),
                )
                row = cur.fetchone()
        if not row:
            return jsonify({"error": f"Gold purchase entry {entry_id} not found."}), 404
        return jsonify({"deletedId": row[0]}), 200
    finally:
        conn.close()
