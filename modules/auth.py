import hmac
import os
from functools import wraps
from urllib.parse import urlparse

from flask import Blueprint, current_app, jsonify, redirect, render_template_string, request
from flask_login import LoginManager, UserMixin, current_user, login_user, logout_user
from flask_wtf.csrf import CSRFProtect, validate_csrf
from werkzeug.security import check_password_hash
from wtforms import ValidationError

bp = Blueprint("auth", __name__)

login_manager = LoginManager()
csrf = CSRFProtect()

_LOGIN_HTML_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "static", "login.html"
)
_GLOBAL_CSRF_BLUEPRINTS = frozenset({"auth", "finance_status_ui"})


def load_dotenv(dotenv_path=None):
    """Load simple KEY=VALUE pairs from .env into os.environ if not already set."""
    if dotenv_path is None:
        dotenv_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), ".env"
        )
    if not os.path.isfile(dotenv_path):
        return
    try:
        with open(dotenv_path, "r", encoding="utf-8") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if (
                    len(value) >= 2
                    and value[0] == value[-1]
                    and value[0] in ('"', "'")
                ):
                    value = value[1:-1]
                if key:
                    os.environ.setdefault(key, value)
    except OSError:
        pass


class FinanceUser(UserMixin):
    """Authenticated user for the Finance Status Tracker module."""

    def __init__(self, username):
        self.id = username


@login_manager.user_loader
def load_user(user_id):
    expected_user = (os.environ.get("FINANCE_USER") or "").strip()
    if expected_user and user_id == expected_user:
        return FinanceUser(user_id)
    return None


@login_manager.unauthorized_handler
def handle_unauthorized():
    if request.path.startswith("/api/"):
        return jsonify({"error": "Authentication required"}), 401
    next_target = (
        request.full_path.rstrip("?") if request.query_string else request.path
    )
    return redirect(f"/login?next={next_target}")


def _is_safe_next_url(target):
    if not target or not isinstance(target, str):
        return False
    if not target.startswith("/") or target.startswith("//"):
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == ""


def _render_login_page(error=None, next_url="/finance-status", username="", status=200):
    with open(_LOGIN_HTML_PATH, "r", encoding="utf-8") as handle:
        template = handle.read()
    return (
        render_template_string(
            template,
            error=error,
            next_url=next_url,
            username=username,
        ),
        status,
    )


@bp.route("/login", methods=["GET", "POST"])
def login():
    raw_next = request.values.get("next") or "/finance-status"
    safe_next = raw_next if _is_safe_next_url(raw_next) else "/finance-status"

    if request.method == "GET":
        return _render_login_page(next_url=safe_next)

    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    expected_user = (os.environ.get("FINANCE_USER") or "").strip()
    expected_hash = (os.environ.get("FINANCE_PASS_HASH") or "").strip()
    if not expected_user or not expected_hash:
        return _render_login_page(
            error="Finance authentication is not configured.",
            next_url=safe_next,
            username=username,
            status=500,
        )

    if hmac.compare_digest(username, expected_user) and check_password_hash(
        expected_hash, password
    ):
        login_user(FinanceUser(expected_user))
        return redirect(safe_next)

    return _render_login_page(
        error="Invalid username or password.",
        next_url=safe_next,
        username=username,
        status=401,
    )


@bp.post("/logout")
def logout():
    logout_user()
    return redirect("/")


def finance_auth_required(view_fn):
    """Dual auth for secured Finance APIs: Bearer token OR session + CSRF."""

    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if current_app.config.get("LOGIN_DISABLED"):
            return view_fn(*args, **kwargs)

        # Path A: Direct Bearer Token Authentication (constant-time comparison)
        expected_token = (os.environ.get("FINANCE_API_TOKEN") or "").strip()
        auth_header = request.headers.get("Authorization") or ""
        if expected_token and auth_header.startswith("Bearer "):
            provided_token = auth_header[len("Bearer "):].strip()
            if provided_token and hmac.compare_digest(provided_token, expected_token):
                return view_fn(*args, **kwargs)

        # Path B: Browser Session + CSRF Authentication
        if current_user.is_authenticated:
            if request.method in ("POST", "PUT", "PATCH", "DELETE"):
                csrf_token = request.headers.get("X-CSRFToken") or ""
                try:
                    validate_csrf(csrf_token)
                except ValidationError:
                    return jsonify({"error": "Invalid or missing CSRF token"}), 400
            return view_fn(*args, **kwargs)

        # Path C: Unauthenticated Rejection
        return jsonify({"error": "Authentication required"}), 401

    return wrapped


def init_auth(app):
    """Initialize Flask-Login and selective CSRFProtect for Finance routes."""
    load_dotenv()
    secret_key = (os.environ.get("SECRET_KEY") or "").strip()
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = secret_key or os.urandom(32)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    login_manager.init_app(app)
    csrf.init_app(app)

    for bp_name, bp_obj in list(app.blueprints.items()):
        if bp_name not in _GLOBAL_CSRF_BLUEPRINTS:
            csrf.exempt(bp_obj)
