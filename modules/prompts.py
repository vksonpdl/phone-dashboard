import threading
from flask import Blueprint, jsonify, request
from modules.auth import finance_auth_required

import modules.financial_status as fs

bp = Blueprint("prompts", __name__, url_prefix="/api/v1/prompts")


@bp.before_request
@finance_auth_required
def _require_finance_auth():
    return None

_schema_lock = threading.Lock()
_schema_initialized = False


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
                CREATE TABLE IF NOT EXISTS prompts (
                    id BIGSERIAL PRIMARY KEY,
                    title VARCHAR(200) NOT NULL UNIQUE,
                    prompt_text TEXT NOT NULL,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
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


def _validate_title(value):
    if not isinstance(value, str) or not value.strip():
        raise fs.ValidationError("title must be a non-empty string")
    cleaned = value.strip()
    if len(cleaned) > 200:
        raise fs.ValidationError("title must be 200 characters or fewer")
    return cleaned


def _validate_prompt_text(value):
    if not isinstance(value, str) or not value.strip():
        raise fs.ValidationError("promptText must be a non-empty string")
    # Preserve exact newlines, indentation, and bullet points
    return value


def _serialize_prompt(row):
    return {
        "id": row[0],
        "title": row[1],
        "promptText": row[2],
        "createdAt": fs._format_timestamp(row[3]),
        "updatedAt": fs._format_timestamp(row[4]),
    }


@bp.get("")
def list_prompts():
    try:
        conn = _get_ready_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, title, prompt_text, created_at, updated_at
                    FROM prompts
                    ORDER BY updated_at DESC, id DESC
                    """
                )
                items = [_serialize_prompt(row) for row in cur.fetchall()]
            return jsonify({"items": items}), 200
        finally:
            conn.close()
    except Exception as exc:
        return fs._error_response(exc)


@bp.post("")
def create_prompt():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    try:
        title = _validate_title(payload.get("title"))
        prompt_text = _validate_prompt_text(payload.get("promptText"))

        conn = _get_ready_connection()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    try:
                        cur.execute(
                            """
                            INSERT INTO prompts (title, prompt_text)
                            VALUES (%s, %s)
                            RETURNING id, title, prompt_text, created_at, updated_at
                            """,
                            (title, prompt_text),
                        )
                    except Exception as exc:
                        if fs._is_unique_violation(exc):
                            raise fs.ConflictError(f"Prompt title '{title}' already exists") from exc
                        raise
                    row = cur.fetchone()
            return jsonify(_serialize_prompt(row)), 201
        finally:
            conn.close()
    except Exception as exc:
        return fs._error_response(exc)


@bp.route("/<int:prompt_id>", methods=["PUT", "PATCH"])
def update_prompt(prompt_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    try:
        is_patch = request.method == "PATCH"
        if is_patch and "title" not in payload and "promptText" not in payload:
            raise fs.ValidationError("At least one of title or promptText must be provided")

        new_title = _validate_title(payload.get("title")) if (not is_patch or "title" in payload) else None
        new_text = _validate_prompt_text(payload.get("promptText")) if (not is_patch or "promptText" in payload) else None

        conn = _get_ready_connection()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT id, title, prompt_text, created_at, updated_at FROM prompts WHERE id = %s",
                        (prompt_id,),
                    )
                    existing = cur.fetchone()
                    if existing is None:
                        raise fs.NotFoundError(f"Prompt {prompt_id} not found")

                    final_title = new_title if new_title is not None else existing[1]
                    final_text = new_text if new_text is not None else existing[2]

                    try:
                        cur.execute(
                            """
                            UPDATE prompts
                            SET title = %s,
                                prompt_text = %s,
                                updated_at = CURRENT_TIMESTAMP
                            WHERE id = %s
                            RETURNING id, title, prompt_text, created_at, updated_at
                            """,
                            (final_title, final_text, prompt_id),
                        )
                    except Exception as exc:
                        if fs._is_unique_violation(exc):
                            raise fs.ConflictError(f"Prompt title '{final_title}' already exists") from exc
                        raise
                    row = cur.fetchone()
            return jsonify(_serialize_prompt(row)), 200
        finally:
            conn.close()
    except Exception as exc:
        return fs._error_response(exc)


@bp.delete("/<int:prompt_id>")
def delete_prompt(prompt_id):
    try:
        conn = _get_ready_connection()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM prompts WHERE id = %s RETURNING id", (prompt_id,))
                    row = cur.fetchone()
                    if row is None:
                        raise fs.NotFoundError(f"Prompt {prompt_id} not found")
            return jsonify({"deleted": True, "id": prompt_id}), 200
        finally:
            conn.close()
    except Exception as exc:
        return fs._error_response(exc)
