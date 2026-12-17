from flask import Blueprint, send_from_directory

bp = Blueprint("finance_status_ui", __name__)


@bp.get("/finance-status")
def serve_finance_status_spa():
    return send_from_directory("static", "finance-status.html")
