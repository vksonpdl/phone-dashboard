import os
from flask import Blueprint, render_template_string
from flask_login import login_required

bp = Blueprint("finance_status_ui", __name__)

_FINANCE_HTML_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "static", "finance-status.html"
)


@bp.get("/finance-status")
@login_required
def serve_finance_status_spa():
    with open(_FINANCE_HTML_PATH, "r", encoding="utf-8") as handle:
        return render_template_string(handle.read())
