import logging
import mimetypes
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.engine import make_url
from werkzeug.exceptions import HTTPException

WEB_ROOT = Path(__file__).resolve().parents[1]
ROOT = WEB_ROOT  # Backward-compatible alias for existing scripts/tests
PROJECT_ROOT = WEB_ROOT.parent
GOLD_DIR = PROJECT_ROOT / "data" / "3_gold"
SILVER_DIR = PROJECT_ROOT / "data" / "2_silver"
CONFIGS_DIR = PROJECT_ROOT / "configs"
REPORTS_DIR = PROJECT_ROOT / "reports"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

db = SQLAlchemy()


def create_app(config=None):
    # Windows registry may map .js to text/plain; nosniff then blocks every script.
    mimetypes.add_type("text/javascript", ".js")
    mimetypes.add_type("text/css", ".css")
    load_dotenv(ROOT / ".env")
    app = Flask(__name__)
    uri = os.getenv("DATABASE_URL")
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI=uri or "mysql+pymysql://unconfigured@127.0.0.1/retailiq",
        DATABASE_CONFIGURED=bool(uri),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True, "pool_recycle": 1800,
                                   "connect_args": {"connect_timeout": 2}},
        MAX_CONTENT_LENGTH=32 * 1024,
    )
    if config:
        app.config.update(config)
    if make_url(app.config["SQLALCHEMY_DATABASE_URI"]).drivername != "mysql+pymysql":
        raise ValueError("RetailIQ requires MySQL via mysql+pymysql; no SQLite fallback.")
    db.init_app(app)
    from . import models  # noqa: F401
    from .routes import api, pages
    from .cli import register_cli
    app.register_blueprint(pages)
    app.register_blueprint(api, url_prefix="/api")
    register_cli(app)
    logging.basicConfig(level=logging.INFO)

    @app.url_defaults
    def static_version(endpoint, values):
        if endpoint == "static" and "filename" in values:
            asset = Path(app.static_folder) / values["filename"]
            if asset.is_file():
                values.setdefault("v", str(asset.stat().st_mtime_ns))

    @app.errorhandler(Exception)
    def handle_error(exc):
        from .services import AppError
        from sqlalchemy.exc import SQLAlchemyError
        db.session.rollback()
        if isinstance(exc, AppError):
            message, code = str(exc), exc.status
        elif isinstance(exc, HTTPException):
            message, code = exc.description, exc.code
        elif isinstance(exc, SQLAlchemyError):
            current_message = "MySQL tạm thời không sẵn sàng. Kiểm tra kết nối và nhật ký trước khi thử lại giao dịch."
            app.logger.warning("Database operation failed; transaction rolled back")
            message, code = current_message, 503
            app.extensions.pop("db_health", None)
        else:
            app.logger.exception("Unhandled request error")
            message, code = "Không thể hoàn tất yêu cầu. Vui lòng thử lại.", 500
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error={"message": message, "status": code}), code
        return app.jinja_env.get_template("error.html").render(message=message, code=code), code

    @app.after_request
    def headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; font-src 'self'; connect-src 'self'; "
            "frame-ancestors 'self'; base-uri 'self'; form-action 'self'"
        )
        return response

    return app
