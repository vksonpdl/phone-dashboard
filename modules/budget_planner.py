"""Budget Planner Blueprint (/api/v1/finance/budget-planner)."""

import datetime
import logging
import re
import threading
from flask import Blueprint, jsonify, request
from werkzeug.exceptions import HTTPException

import modules.financial_status as fs
from modules.auth import finance_auth_required
from modules.finance_crypto import decrypt_value, encrypt_value

bp = Blueprint("budget_planner", __name__, url_prefix="/api/v1/finance/budget-planner")
logger = logging.getLogger(__name__)

PAYMENT_TYPES = ("Credit Card", "Online Transaction")
SPEND_TYPES = ("Investment", "Expense")
_PERIOD_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

_schema_lock = threading.Lock()
_schema_initialized = False


@bp.before_request
@finance_auth_required
def _require_budget_planner_auth():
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
                CREATE TABLE IF NOT EXISTS budget_planner_items (
                    id BIGSERIAL PRIMARY KEY,
                    planner_period VARCHAR(7) NOT NULL,
                    category TEXT NOT NULL,
                    total_amount TEXT NOT NULL,
                    paid_amount TEXT NOT NULL,
                    pending_amount TEXT NOT NULL,
                    payment_type TEXT NOT NULL,
                    spend_type TEXT NOT NULL,
                    is_default TEXT,
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                ALTER TABLE budget_planner_items
                ADD COLUMN IF NOT EXISTS is_default TEXT
                """
            )
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_budget_planner_period
                ON budget_planner_items (planner_period)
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


@bp.errorhandler(Exception)
def _handle_unexpected_error(err):
    if isinstance(err, HTTPException):
        return jsonify({"error": err.description}), err.code
    logger.exception("Unhandled error in Budget Planner API: %s", err)
    return jsonify({"error": str(err) or "Internal server error"}), 500


def _validate_period(raw_period):
    val = (raw_period or "").strip()
    if not _PERIOD_RE.match(val):
        raise fs.ValidationError("plannerPeriod must be a valid YYYY-MM month.")
    return val


def _parse_non_negative_float(raw, field_name):
    if raw is None or isinstance(raw, bool):
        raise fs.ValidationError(f"{field_name} must be a non-negative number.")
    try:
        val = float(raw)
    except (TypeError, ValueError) as exc:
        raise fs.ValidationError(f"{field_name} must be a valid number.") from exc
    if val != val or val < 0:
        raise fs.ValidationError(f"{field_name} must be >= 0.")
    return round(val, 2)


def _validate_item_payload(data):
    if not isinstance(data, dict):
        raise fs.ValidationError("JSON body is required.")
    period = _validate_period(data.get("plannerPeriod"))
    category = (data.get("category") or "").strip()
    if not category:
        raise fs.ValidationError("category is required.")
    if len(category) > 200:
        raise fs.ValidationError("category must be 200 characters or fewer.")

    total_amount = _parse_non_negative_float(data.get("totalAmount"), "totalAmount")
    paid_amount = _parse_non_negative_float(data.get("paidAmount"), "paidAmount")
    pending_amount = round(total_amount - paid_amount, 2)

    payment_type = (data.get("paymentType") or "").strip()
    if payment_type not in PAYMENT_TYPES:
        raise fs.ValidationError(f"paymentType must be one of: {', '.join(PAYMENT_TYPES)}.")

    spend_type = (data.get("spendType") or "").strip()
    if spend_type not in SPEND_TYPES:
        raise fs.ValidationError(f"spendType must be one of: {', '.join(SPEND_TYPES)}.")

    raw_default = data.get("isDefault", False)
    if not isinstance(raw_default, bool):
        raise fs.ValidationError("isDefault must be a boolean.")

    return period, category, total_amount, paid_amount, pending_amount, payment_type, spend_type, raw_default


def _deserialize_is_default(raw_val):
    if raw_val is None or raw_val == "":
        return False
    return (decrypt_value(raw_val, str) or "").strip().lower() == "true"


def _serialize_item(row):
    total_val = decrypt_value(row[3], float)
    paid_val = decrypt_value(row[4], float)
    pending_val = decrypt_value(row[5], float)
    is_default = _deserialize_is_default(row[8])
    return {
        "id": int(row[0]),
        "plannerPeriod": row[1],
        "category": decrypt_value(row[2], str) or "",
        "totalAmount": total_val,
        "paidAmount": paid_val,
        "pendingAmount": pending_val,
        "paymentType": decrypt_value(row[6], str) or "",
        "spendType": decrypt_value(row[7], str) or "",
        "isDefault": is_default,
        "createdAt": row[9].isoformat() if hasattr(row[9], "isoformat") else row[9],
        "updatedAt": row[10].isoformat() if hasattr(row[10], "isoformat") else row[10],
    }


def _next_period(period):
    year, month = int(period[:4]), int(period[5:7])
    if month == 12:
        return f"{year + 1:04d}-01"
    return f"{year:04d}-{month + 1:02d}"


@bp.route("", methods=["GET"])
def list_budget_items():
    raw_period = request.args.get("period")
    if raw_period is None or not raw_period.strip():
        period = datetime.date.today().strftime("%Y-%m")
    else:
        period = _validate_period(raw_period)

    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, planner_period, category, total_amount, paid_amount,
                       pending_amount, payment_type, spend_type, is_default, created_at, updated_at
                FROM budget_planner_items
                WHERE planner_period = %s
                ORDER BY id ASC
                """,
                (period,),
            )
            rows = cur.fetchall()
        items = [_serialize_item(r) for r in rows]
        return jsonify({"period": period, "items": items}), 200
    finally:
        conn.close()


@bp.route("", methods=["POST"])
def create_budget_item():
    data = request.get_json(silent=True) or {}
    period, category, total_amount, paid_amount, pending_amount, payment_type, spend_type, is_default = _validate_item_payload(data)

    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO budget_planner_items (
                    planner_period, category, total_amount, paid_amount,
                    pending_amount, payment_type, spend_type, is_default
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, planner_period, category, total_amount, paid_amount,
                          pending_amount, payment_type, spend_type, is_default, created_at, updated_at
                """,
                (
                    period,
                    encrypt_value(category),
                    encrypt_value(total_amount),
                    encrypt_value(paid_amount),
                    encrypt_value(pending_amount),
                    encrypt_value(payment_type),
                    encrypt_value(spend_type),
                    encrypt_value("true" if is_default else "false"),
                ),
            )
            row = cur.fetchone()
        conn.commit()
        return jsonify(_serialize_item(row)), 201
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@bp.route("/<int:item_id>", methods=["PUT"])
def update_budget_item(item_id):
    data = request.get_json(silent=True) or {}
    period, category, total_amount, paid_amount, pending_amount, payment_type, spend_type, is_default = _validate_item_payload(data)

    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE budget_planner_items
                SET planner_period = %s,
                    category = %s,
                    total_amount = %s,
                    paid_amount = %s,
                    pending_amount = %s,
                    payment_type = %s,
                    spend_type = %s,
                    is_default = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING id, planner_period, category, total_amount, paid_amount,
                          pending_amount, payment_type, spend_type, is_default, created_at, updated_at
                """,
                (
                    period,
                    encrypt_value(category),
                    encrypt_value(total_amount),
                    encrypt_value(paid_amount),
                    encrypt_value(pending_amount),
                    encrypt_value(payment_type),
                    encrypt_value(spend_type),
                    encrypt_value("true" if is_default else "false"),
                    item_id,
                ),
            )
            row = cur.fetchone()
        if not row:
            conn.rollback()
            return jsonify({"error": "Budget planner item not found."}), 404
        conn.commit()
        return jsonify(_serialize_item(row)), 200
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@bp.route("/<int:item_id>", methods=["DELETE"])
def delete_budget_item(item_id):
    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM budget_planner_items WHERE id = %s RETURNING id", (item_id,))
            row = cur.fetchone()
        if not row:
            conn.rollback()
            return jsonify({"error": "Budget planner item not found."}), 404
        conn.commit()
        return jsonify({"deleted": True, "id": item_id}), 200
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@bp.route("/clone", methods=["POST"])
def clone_budget_items():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        raise fs.ValidationError("JSON body is required.")
    source_period = _validate_period(data.get("sourcePeriod"))
    target_period = _next_period(source_period)

    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, planner_period, category, total_amount, paid_amount,
                       pending_amount, payment_type, spend_type, is_default, created_at, updated_at
                FROM budget_planner_items
                WHERE planner_period = %s
                ORDER BY id ASC
                """,
                (source_period,),
            )
            source_rows = cur.fetchall()

            cur.execute(
                """
                SELECT category
                FROM budget_planner_items
                WHERE planner_period = %s
                """,
                (target_period,),
            )
            target_rows = cur.fetchall()

            existing_categories = {
                (decrypt_value(r[0], str) or "").strip().lower()
                for r in target_rows
            }

            cloned_count = 0
            skipped_count = 0
            for r in source_rows:
                item = _serialize_item(r)
                cat_key = item["category"].strip().lower()
                if cat_key in existing_categories:
                    skipped_count += 1
                    continue
                total_amt = round(float(item["totalAmount"]), 2) if item["isDefault"] else 0.0
                cur.execute(
                    """
                    INSERT INTO budget_planner_items (
                        planner_period, category, total_amount, paid_amount,
                        pending_amount, payment_type, spend_type, is_default
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        target_period,
                        encrypt_value(item["category"]),
                        encrypt_value(total_amt),
                        encrypt_value(0.0),
                        encrypt_value(total_amt),
                        encrypt_value(item["paymentType"]),
                        encrypt_value(item["spendType"]),
                        encrypt_value("true" if item["isDefault"] else "false"),
                    ),
                )
                existing_categories.add(cat_key)
                cloned_count += 1

        conn.commit()
        return jsonify({
            "sourcePeriod": source_period,
            "targetPeriod": target_period,
            "clonedCount": cloned_count,
            "skippedCount": skipped_count,
        }), 200
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
