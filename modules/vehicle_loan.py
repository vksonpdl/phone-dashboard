"""Vehicle Loan Details Blueprint (/api/v1/finance/vehicle-loan)."""

import datetime
import logging
import threading
from flask import Blueprint, jsonify, request
from werkzeug.exceptions import HTTPException

import modules.financial_status as fs
from modules.auth import finance_auth_required
from modules.finance_crypto import decrypt_value, encrypt_value

bp = Blueprint("vehicle_loan", __name__, url_prefix="/api/v1/finance/vehicle-loan")
logger = logging.getLogger(__name__)

PAYMENT_STATUSES = ("Completed", "Pending", "Inprogress")

_schema_lock = threading.Lock()
_schema_initialized = False


@bp.before_request
@finance_auth_required
def _require_vehicle_loan_auth():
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
                CREATE TABLE IF NOT EXISTS vehicle_loan_details (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    borrower_name TEXT NOT NULL DEFAULT '',
                    loan_account_no TEXT NOT NULL DEFAULT '',
                    vehicle_details TEXT NOT NULL DEFAULT '',
                    branch_ifsc TEXT NOT NULL DEFAULT '',
                    sanction_date DATE,
                    sanction_amount TEXT,
                    interest_rate TEXT,
                    loan_tenure TEXT NOT NULL DEFAULT '',
                    monthly_emi TEXT,
                    first_installment_date DATE,
                    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                ALTER TABLE vehicle_loan_details
                ALTER COLUMN interest_rate TYPE TEXT USING interest_rate::TEXT
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS vehicle_loan_payments (
                    id BIGSERIAL PRIMARY KEY,
                    payment_date DATE NOT NULL,
                    emi_amount TEXT NOT NULL,
                    interest_payment TEXT NOT NULL,
                    principal_payment TEXT NOT NULL,
                    status VARCHAR(20) NOT NULL CHECK (
                        status IN ('Completed', 'Pending', 'Inprogress')
                    ),
                    notes TEXT NOT NULL DEFAULT '',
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
    return jsonify({"error": err.description or str(err)}), err.code


@bp.errorhandler(Exception)
def _handle_unexpected_error(err):
    logger.exception("Unhandled error in Vehicle Loan API: %s", err)
    return jsonify({"error": "Internal server error"}), 500


def _parse_date(value, field_name):
    if value is None or str(value).strip() == "":
        raise fs.ValidationError(f"{field_name} is required.")
    raw = str(value).strip()
    try:
        return datetime.date.fromisoformat(raw)
    except ValueError as exc:
        raise fs.ValidationError(f"{field_name} must be a valid YYYY-MM-DD date.") from exc


def _parse_positive_float(value, field_name, precision=2):
    if value is None or value == "":
        raise fs.ValidationError(f"{field_name} is required.")
    try:
        num = round(float(value), precision)
    except (TypeError, ValueError) as exc:
        raise fs.ValidationError(f"{field_name} must be a valid number.") from exc
    if not (num > 0):
        raise fs.ValidationError(f"{field_name} must be a positive number.")
    return num


def _parse_non_negative_float(value, field_name, precision=2):
    if value is None or value == "":
        raise fs.ValidationError(f"{field_name} is required.")
    try:
        num = round(float(value), precision)
    except (TypeError, ValueError) as exc:
        raise fs.ValidationError(f"{field_name} must be a valid number.") from exc
    if num < 0:
        raise fs.ValidationError(f"{field_name} must be zero or positive.")
    return num


def _require_non_empty_text(value, field_name, max_len=200):
    cleaned = str(value or "").strip()
    if not cleaned:
        raise fs.ValidationError(f"{field_name} is required.")
    if len(cleaned) > max_len:
        raise fs.ValidationError(f"{field_name} must be {max_len} characters or fewer.")
    return cleaned


def _parse_interest_rates(value):
    if value is None or str(value).strip() == "":
        raise fs.ValidationError("interestRate is required.")
    raw = str(value).strip()
    parts = [p.strip().rstrip("%").strip() for p in raw.split(",")]
    if not parts or any(not p for p in parts):
        raise fs.ValidationError("interestRate must contain valid positive number(s).")
    parsed = []
    for p in parts:
        parsed.append(str(_parse_positive_float(p, "interestRate", 2)))
    return ", ".join(parsed)


def _validate_loan_payload(data):
    if not isinstance(data, dict):
        raise fs.ValidationError("Request body must be a JSON object.")
    borrower_name = _require_non_empty_text(data.get("borrowerName"), "borrowerName", 150)
    loan_account_no = _require_non_empty_text(data.get("loanAccountNo"), "loanAccountNo", 100)
    vehicle_details = _require_non_empty_text(data.get("vehicleDetails"), "vehicleDetails", 200)
    branch_ifsc = _require_non_empty_text(data.get("branchIfsc"), "branchIfsc", 120)
    sanction_date = _parse_date(data.get("sanctionDate"), "sanctionDate")
    sanction_amount = _parse_positive_float(data.get("sanctionAmount"), "sanctionAmount", 2)
    interest_rate = _parse_interest_rates(data.get("interestRate"))
    loan_tenure = _require_non_empty_text(data.get("loanTenure"), "loanTenure", 80)
    monthly_emi = _parse_positive_float(data.get("monthlyEmi"), "monthlyEmi", 2)
    first_installment_date = _parse_date(data.get("firstInstallmentDate"), "firstInstallmentDate")
    return (
        borrower_name,
        loan_account_no,
        vehicle_details,
        branch_ifsc,
        sanction_date,
        sanction_amount,
        interest_rate,
        loan_tenure,
        monthly_emi,
        first_installment_date,
    )


def _serialize_loan(row):
    if not row:
        return {
            "borrowerName": "",
            "loanAccountNo": "",
            "vehicleDetails": "",
            "branchIfsc": "",
            "sanctionDate": None,
            "sanctionAmount": None,
            "interestRate": None,
            "loanTenure": "",
            "monthlyEmi": None,
            "firstInstallmentDate": None,
            "updatedAt": None,
        }
    return {
        "borrowerName": decrypt_value(row[0], str) or "",
        "loanAccountNo": decrypt_value(row[1], str) or "",
        "vehicleDetails": row[2] or "",
        "branchIfsc": decrypt_value(row[3], str) or "",
        "sanctionDate": row[4].isoformat() if hasattr(row[4], "isoformat") and row[4] else row[4],
        "sanctionAmount": decrypt_value(row[5], float),
        "interestRate": (
            float(row[6])
            if row[6] is not None and "," not in str(row[6])
            else (str(row[6]) if row[6] is not None else None)
        ),
        "loanTenure": row[7] or "",
        "monthlyEmi": decrypt_value(row[8], float),
        "firstInstallmentDate": row[9].isoformat() if hasattr(row[9], "isoformat") and row[9] else row[9],
        "updatedAt": row[10].isoformat() if hasattr(row[10], "isoformat") and row[10] else row[10],
    }


@bp.get("")
def get_vehicle_loan():
    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT borrower_name, loan_account_no, vehicle_details, branch_ifsc,
                       sanction_date, sanction_amount, interest_rate, loan_tenure,
                       monthly_emi, first_installment_date, updated_at
                FROM vehicle_loan_details
                WHERE id = 1
                """
            )
            row = cur.fetchone()
        return jsonify(_serialize_loan(row)), 200
    finally:
        conn.close()


@bp.route("", methods=["PUT", "POST"])
def upsert_vehicle_loan():
    data = request.get_json(silent=True)
    (
        borrower_name,
        loan_account_no,
        vehicle_details,
        branch_ifsc,
        sanction_date,
        sanction_amount,
        interest_rate,
        loan_tenure,
        monthly_emi,
        first_installment_date,
    ) = _validate_loan_payload(data)

    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO vehicle_loan_details (
                        id, borrower_name, loan_account_no, vehicle_details, branch_ifsc,
                        sanction_date, sanction_amount, interest_rate, loan_tenure,
                        monthly_emi, first_installment_date, updated_at
                    )
                    VALUES (1, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                    ON CONFLICT (id) DO UPDATE SET
                        borrower_name = EXCLUDED.borrower_name,
                        loan_account_no = EXCLUDED.loan_account_no,
                        vehicle_details = EXCLUDED.vehicle_details,
                        branch_ifsc = EXCLUDED.branch_ifsc,
                        sanction_date = EXCLUDED.sanction_date,
                        sanction_amount = EXCLUDED.sanction_amount,
                        interest_rate = EXCLUDED.interest_rate,
                        loan_tenure = EXCLUDED.loan_tenure,
                        monthly_emi = EXCLUDED.monthly_emi,
                        first_installment_date = EXCLUDED.first_installment_date,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING borrower_name, loan_account_no, vehicle_details, branch_ifsc,
                              sanction_date, sanction_amount, interest_rate, loan_tenure,
                              monthly_emi, first_installment_date, updated_at
                    """,
                    (
                        encrypt_value(borrower_name),
                        encrypt_value(loan_account_no),
                        vehicle_details,
                        encrypt_value(branch_ifsc),
                        sanction_date,
                        encrypt_value(sanction_amount),
                        interest_rate,
                        loan_tenure,
                        encrypt_value(monthly_emi),
                        first_installment_date,
                    ),
                )
                row = cur.fetchone()
        return jsonify(_serialize_loan(row)), 200
    finally:
        conn.close()


def _validate_payment_payload(data):
    if not isinstance(data, dict):
        raise fs.ValidationError("Request body must be a JSON object.")
    payment_date = _parse_date(data.get("paymentDate"), "paymentDate")
    emi_amount = _parse_positive_float(data.get("emiAmount"), "emiAmount", 2)
    interest_payment = _parse_non_negative_float(data.get("interestPayment"), "interestPayment", 2)
    principal_payment = _parse_non_negative_float(data.get("principalPayment"), "principalPayment", 2)
    status = str(data.get("status") or "").strip()
    if status not in PAYMENT_STATUSES:
        raise fs.ValidationError(f"status must be one of: {', '.join(PAYMENT_STATUSES)}.")
    notes = str(data.get("notes") or "").strip()
    if len(notes) > 500:
        raise fs.ValidationError("notes must be 500 characters or fewer.")
    return payment_date, emi_amount, interest_payment, principal_payment, status, notes


def _serialize_payment(row):
    return {
        "id": row[0],
        "paymentDate": row[1].isoformat() if hasattr(row[1], "isoformat") and row[1] else row[1],
        "emiAmount": decrypt_value(row[2], float),
        "interestPayment": decrypt_value(row[3], float),
        "principalPayment": decrypt_value(row[4], float),
        "status": row[5],
        "notes": decrypt_value(row[6], str) or "",
        "createdAt": row[7].isoformat() if hasattr(row[7], "isoformat") and row[7] else row[7],
        "updatedAt": row[8].isoformat() if hasattr(row[8], "isoformat") and row[8] else row[8],
    }


@bp.get("/payments")
def list_vehicle_loan_payments():
    conn = _get_ready_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, payment_date, emi_amount, interest_payment, principal_payment,
                       status, notes, created_at, updated_at
                FROM vehicle_loan_payments
                ORDER BY payment_date ASC, id ASC
                """
            )
            rows = cur.fetchall()
        items = [_serialize_payment(r) for r in rows]
        return jsonify({"items": items}), 200
    finally:
        conn.close()


@bp.post("/payments")
def create_vehicle_loan_payment():
    data = request.get_json(silent=True)
    payment_date, emi_amount, interest_payment, principal_payment, status, notes = _validate_payment_payload(data)
    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO vehicle_loan_payments (
                        payment_date, emi_amount, interest_payment,
                        principal_payment, status, notes
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id, payment_date, emi_amount, interest_payment,
                              principal_payment, status, notes, created_at, updated_at
                    """,
                    (
                        payment_date,
                        encrypt_value(emi_amount),
                        encrypt_value(interest_payment),
                        encrypt_value(principal_payment),
                        status,
                        encrypt_value(notes),
                    ),
                )
                row = cur.fetchone()
        return jsonify(_serialize_payment(row)), 201
    finally:
        conn.close()


@bp.put("/payments/<int:payment_id>")
def update_vehicle_loan_payment(payment_id):
    data = request.get_json(silent=True)
    payment_date, emi_amount, interest_payment, principal_payment, status, notes = _validate_payment_payload(data)
    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE vehicle_loan_payments
                    SET payment_date = %s,
                        emi_amount = %s,
                        interest_payment = %s,
                        principal_payment = %s,
                        status = %s,
                        notes = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    RETURNING id, payment_date, emi_amount, interest_payment,
                              principal_payment, status, notes, created_at, updated_at
                    """,
                    (
                        payment_date,
                        encrypt_value(emi_amount),
                        encrypt_value(interest_payment),
                        encrypt_value(principal_payment),
                        status,
                        encrypt_value(notes),
                        payment_id,
                    ),
                )
                row = cur.fetchone()
        if not row:
            return jsonify({"error": f"Vehicle loan payment {payment_id} not found."}), 404
        return jsonify(_serialize_payment(row)), 200
    finally:
        conn.close()


@bp.delete("/payments/<int:payment_id>")
def delete_vehicle_loan_payment(payment_id):
    conn = _get_ready_connection()
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM vehicle_loan_payments WHERE id = %s RETURNING id",
                    (payment_id,),
                )
                deleted = cur.fetchone()
        if not deleted:
            return jsonify({"error": f"Vehicle loan payment {payment_id} not found."}), 404
        return jsonify({"deleted": True, "id": payment_id}), 200
    finally:
        conn.close()
