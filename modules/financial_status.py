import os
import re
import threading
from flask import Blueprint, jsonify, request

try:
    import psycopg
    from psycopg import errors as pg_errors
except ImportError:  # pragma: no cover - handled gracefully at runtime
    psycopg = None
    pg_errors = None

bp = Blueprint("financial_status", __name__, url_prefix="/api/v1/financial-status")

TYPE_OF_FUND_SEEDS = (
    "Savings",
    "Emergency Fund",
    "Kuri",
    "Investment",
    "Debt",
    "Retirement Fund",
)

ASSET_CLASS_TYPE_SEEDS = (
    "Kunhimangalam Service Bank",
    "Madai Service Bank",
    "HDFC",
    "SBI",
    "Mutual Fund",
    "Kuri",
    "Stock",
    "SVG",
    "Physical Gold",
    "NPS",
    "Provident Fund",
    "Credit Card",
)

YEAR_MONTH_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1

_schema_lock = threading.Lock()
_schema_initialized = False


class ValidationError(Exception):
    """Raised when request input fails validation."""


class ConflictError(Exception):
    """Raised when a uniqueness constraint is violated."""


class NotFoundError(Exception):
    """Raised when a requested record does not exist."""


class DatabaseUnavailableError(Exception):
    """Raised when PostgreSQL configuration is missing or unreachable."""


def _normalize_dsn(raw_url):
    url = (raw_url or "").strip()
    if url.startswith("jdbc:postgresql://"):
        return url[len("jdbc:"):]
    return url


def _get_db_config():
    raw_url = os.environ.get("SPRING_DATASOURCE_SAVIGS_URL") or os.environ.get("DATABASE_URL")
    dsn = _normalize_dsn(raw_url)
    if not dsn:
        raise DatabaseUnavailableError(
            "PostgreSQL datasource URL is not configured (set SPRING_DATASOURCE_SAVIGS_URL)"
        )

    username = os.environ.get("SPRING_DATASOURCE_USERNAME")
    password = os.environ.get("SPRING_DATASOURCE_PASSWORD")
    connect_kwargs = {"connect_timeout": 5}
    if username:
        connect_kwargs["user"] = username
    if password is not None:
        connect_kwargs["password"] = password
    return dsn, connect_kwargs


def _open_connection():
    if psycopg is None:
        raise DatabaseUnavailableError("PostgreSQL driver (psycopg) is not installed")

    dsn, connect_kwargs = _get_db_config()
    try:
        return psycopg.connect(dsn, **connect_kwargs)
    except Exception as exc:
        raise DatabaseUnavailableError(f"Unable to connect to PostgreSQL: {exc}") from exc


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
                CREATE TABLE IF NOT EXISTS type_of_fund (
                    id BIGSERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL UNIQUE
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS asset_class_type (
                    id BIGSERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL UNIQUE
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS financial_status (
                    id BIGSERIAL PRIMARY KEY,
                    year_month VARCHAR(7) NOT NULL,
                    type_of_fund_id BIGINT NOT NULL REFERENCES type_of_fund(id),
                    asset_class_type_id BIGINT NOT NULL REFERENCES asset_class_type(id),
                    current_status BIGINT NOT NULL,
                    created_date_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    last_updated_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT uq_financial_status_period_fund_asset
                        UNIQUE (year_month, type_of_fund_id, asset_class_type_id)
                )
                """
            )
            for name in TYPE_OF_FUND_SEEDS:
                cur.execute(
                    "INSERT INTO type_of_fund (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
                    (name,),
                )
            for name in ASSET_CLASS_TYPE_SEEDS:
                cur.execute(
                    "INSERT INTO asset_class_type (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
                    (name,),
                )
        conn.commit()
        _schema_initialized = True


def _get_ready_connection():
    conn = _open_connection()
    try:
        _ensure_schema(conn)
    except Exception:
        conn.close()
        raise
    return conn


def _is_unique_violation(exc):
    if pg_errors is not None and isinstance(exc, pg_errors.UniqueViolation):
        return True
    return getattr(exc, "sqlstate", None) == "23505"


def _validate_year_month(value):
    if not isinstance(value, str) or not YEAR_MONTH_PATTERN.match(value.strip()):
        raise ValidationError("yearMonth must be a valid YYYY-MM string (e.g., 2026-12)")
    return value.strip()


def _validate_lookup_name(value, field_name):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} must be a non-empty string")
    return value.strip()


def _validate_financial_status(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError("financialStatus must be an integer")
    if value < INT64_MIN or value > INT64_MAX:
        raise ValidationError("financialStatus is out of 64-bit signed integer range")
    return value


def _validate_snapshot_item(item):
    if not isinstance(item, dict):
        raise ValidationError("Each financial status item must be a JSON object")

    for required in ("yearMonth", "typeOfFund", "assetClassType", "financialStatus"):
        if required not in item or item[required] is None:
            raise ValidationError(f"Missing required field: {required}")

    return {
        "yearMonth": _validate_year_month(item["yearMonth"]),
        "typeOfFund": _validate_lookup_name(item["typeOfFund"], "typeOfFund"),
        "assetClassType": _validate_lookup_name(item["assetClassType"], "assetClassType"),
        "financialStatus": _validate_financial_status(item["financialStatus"]),
    }


def _fetch_lookup_maps(cur):
    cur.execute("SELECT id, name FROM type_of_fund")
    fund_map = {name: row_id for row_id, name in cur.fetchall()}

    cur.execute("SELECT id, name FROM asset_class_type")
    asset_map = {name: row_id for row_id, name in cur.fetchall()}
    return fund_map, asset_map


def _resolve_lookup_ids(item, fund_map, asset_map):
    fund_id = fund_map.get(item["typeOfFund"])
    if fund_id is None:
        raise ValidationError(f"Unknown typeOfFund: {item['typeOfFund']}")

    asset_id = asset_map.get(item["assetClassType"])
    if asset_id is None:
        raise ValidationError(f"Unknown assetClassType: {item['assetClassType']}")

    return fund_id, asset_id


def _format_timestamp(value):
    return value.isoformat() if hasattr(value, "isoformat") else str(value)


def _serialize_record(row):
    return {
        "id": row[0],
        "yearMonth": row[1],
        "typeOfFund": row[2],
        "assetClassType": row[3],
        "financialStatus": row[4],
        "createdDateTime": _format_timestamp(row[5]),
        "lastUpdatedTime": _format_timestamp(row[6]),
    }


def _error_response(exc):
    if isinstance(exc, ValidationError):
        return jsonify({"error": str(exc)}), 400
    if isinstance(exc, NotFoundError):
        return jsonify({"error": str(exc)}), 404
    if isinstance(exc, ConflictError):
        return jsonify({"error": str(exc)}), 409
    if isinstance(exc, DatabaseUnavailableError):
        return jsonify({"error": str(exc)}), 503
    return jsonify({"error": str(exc)}), 500


@bp.post("")
def create_financial_status_batch():
    payload = request.get_json(silent=True)
    if not isinstance(payload, list) or len(payload) == 0:
        return jsonify({"error": "Request body must be a non-empty JSON array of financial status records"}), 400

    try:
        validated_items = [_validate_snapshot_item(item) for item in payload]
        seen_keys = set()
        for item in validated_items:
            key = (item["yearMonth"], item["typeOfFund"], item["assetClassType"])
            if key in seen_keys:
                raise ConflictError(
                    f"Duplicate financial status entry in batch for {key[0]} / {key[1]} / {key[2]}"
                )
            seen_keys.add(key)

        conn = _get_ready_connection()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    fund_map, asset_map = _fetch_lookup_maps(cur)
                    resolved = [
                        (item, *_resolve_lookup_ids(item, fund_map, asset_map))
                        for item in validated_items
                    ]

                    created = []
                    for item, fund_id, asset_id in resolved:
                        try:
                            cur.execute(
                                """
                                INSERT INTO financial_status
                                    (year_month, type_of_fund_id, asset_class_type_id, current_status)
                                VALUES (%s, %s, %s, %s)
                                RETURNING id, created_date_time, last_updated_time
                                """,
                                (item["yearMonth"], fund_id, asset_id, item["financialStatus"]),
                            )
                        except Exception as exc:
                            if _is_unique_violation(exc):
                                raise ConflictError(
                                    f"Financial status record already exists for "
                                    f"{item['yearMonth']} / {item['typeOfFund']} / {item['assetClassType']}"
                                ) from exc
                            raise

                        row_id, created_at, updated_at = cur.fetchone()
                        created.append(
                            {
                                "id": row_id,
                                "yearMonth": item["yearMonth"],
                                "typeOfFund": item["typeOfFund"],
                                "assetClassType": item["assetClassType"],
                                "financialStatus": item["financialStatus"],
                                "createdDateTime": _format_timestamp(created_at),
                                "lastUpdatedTime": _format_timestamp(updated_at),
                            }
                        )
            return jsonify({"items": created}), 201
        finally:
            conn.close()
    except Exception as exc:
        return _error_response(exc)


@bp.get("")
def list_financial_status():
    try:
        year_month = request.args.get("yearMonth")
        type_of_fund = request.args.get("typeOfFund")
        asset_class_type = request.args.get("assetClassType")

        clauses = []
        params = []
        if year_month is not None:
            clauses.append("fs.year_month = %s")
            params.append(_validate_year_month(year_month))
        if type_of_fund is not None:
            clauses.append("tof.name = %s")
            params.append(_validate_lookup_name(type_of_fund, "typeOfFund"))
        if asset_class_type is not None:
            clauses.append("act.name = %s")
            params.append(_validate_lookup_name(asset_class_type, "assetClassType"))

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        query = f"""
            SELECT fs.id, fs.year_month, tof.name, act.name, fs.current_status,
                   fs.created_date_time, fs.last_updated_time
            FROM financial_status fs
            JOIN type_of_fund tof ON tof.id = fs.type_of_fund_id
            JOIN asset_class_type act ON act.id = fs.asset_class_type_id
            {where_sql}
            ORDER BY fs.year_month DESC, fs.id ASC
        """

        conn = _get_ready_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(query, tuple(params))
                items = [_serialize_record(row) for row in cur.fetchall()]
            return jsonify({"items": items}), 200
        finally:
            conn.close()
    except Exception as exc:
        return _error_response(exc)


@bp.get("/<int:record_id>")
def get_financial_status(record_id):
    try:
        conn = _get_ready_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT fs.id, fs.year_month, tof.name, act.name, fs.current_status,
                           fs.created_date_time, fs.last_updated_time
                    FROM financial_status fs
                    JOIN type_of_fund tof ON tof.id = fs.type_of_fund_id
                    JOIN asset_class_type act ON act.id = fs.asset_class_type_id
                    WHERE fs.id = %s
                    """,
                    (record_id,),
                )
                row = cur.fetchone()
                if row is None:
                    raise NotFoundError(f"Financial status record {record_id} not found")
                return jsonify(_serialize_record(row)), 200
        finally:
            conn.close()
    except Exception as exc:
        return _error_response(exc)


@bp.put("/<int:record_id>")
def update_financial_status(record_id):
    payload = request.get_json(silent=True)
    try:
        item = _validate_snapshot_item(payload)
        conn = _get_ready_connection()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    fund_map, asset_map = _fetch_lookup_maps(cur)
                    fund_id, asset_id = _resolve_lookup_ids(item, fund_map, asset_map)

                    try:
                        cur.execute(
                            """
                            UPDATE financial_status
                            SET year_month = %s,
                                type_of_fund_id = %s,
                                asset_class_type_id = %s,
                                current_status = %s,
                                last_updated_time = CURRENT_TIMESTAMP
                            WHERE id = %s
                            RETURNING id, created_date_time, last_updated_time
                            """,
                            (item["yearMonth"], fund_id, asset_id, item["financialStatus"], record_id),
                        )
                    except Exception as exc:
                        if _is_unique_violation(exc):
                            raise ConflictError(
                                f"Financial status record already exists for "
                                f"{item['yearMonth']} / {item['typeOfFund']} / {item['assetClassType']}"
                            ) from exc
                        raise

                    row = cur.fetchone()
                    if row is None:
                        raise NotFoundError(f"Financial status record {record_id} not found")

                    row_id, created_at, updated_at = row
                    return jsonify(
                        {
                            "id": row_id,
                            "yearMonth": item["yearMonth"],
                            "typeOfFund": item["typeOfFund"],
                            "assetClassType": item["assetClassType"],
                            "financialStatus": item["financialStatus"],
                            "createdDateTime": _format_timestamp(created_at),
                            "lastUpdatedTime": _format_timestamp(updated_at),
                        }
                    ), 200
        finally:
            conn.close()
    except Exception as exc:
        return _error_response(exc)


@bp.delete("/<int:record_id>")
def delete_financial_status(record_id):
    try:
        conn = _get_ready_connection()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute(
                        "DELETE FROM financial_status WHERE id = %s RETURNING id",
                        (record_id,),
                    )
                    row = cur.fetchone()
                    if row is None:
                        raise NotFoundError(f"Financial status record {record_id} not found")
            return jsonify({"deleted": True, "id": record_id}), 200
        finally:
            conn.close()
    except Exception as exc:
        return _error_response(exc)


@bp.get("/lookups")
def get_financial_lookups():
    try:
        conn = _get_ready_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT name FROM type_of_fund ORDER BY id ASC")
                fund_types = [row[0] for row in cur.fetchall()]
                cur.execute("SELECT name FROM asset_class_type ORDER BY id ASC")
                asset_classes = [row[0] for row in cur.fetchall()]
            return jsonify({"typeOfFund": fund_types, "assetClassType": asset_classes}), 200
        finally:
            conn.close()
    except Exception as exc:
        return _error_response(exc)
