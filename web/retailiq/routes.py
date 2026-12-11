import secrets
from pathlib import Path
from flask import Blueprint, abort, jsonify, render_template, request, send_from_directory, session
from sqlalchemy import select
from . import REPORTS_DIR, db
from .models import StockMovement
from . import services as svc

pages = Blueprint("pages", __name__)
api = Blueprint("api", __name__)

ALLOWED_FIGURE_SUFFIXES = {".png", ".jpg", ".jpeg", ".svg", ".webp"}

NAV = [("dashboard", "/", "Tổng quan", "grid"),
       ("products", "/products", "Sản phẩm", "box"),
       ("forecast", "/forecast", "AI Forecast", "spark"),
       ("inventory", "/inventory", "Quản lý tồn kho", "layers"),
       ("alerts", "/alerts", "Cảnh báo & nhập hàng", "bell"),
       ("analytics", "/analytics", "Model Analytics", "chart")]


@pages.context_processor
def globals_for_pages():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return {"nav": NAV, "csrf_token": session["csrf_token"]}


@pages.get("/")
@pages.get("/dashboard")
@pages.get("/products")
@pages.get("/forecast")
@pages.get("/inventory")
@pages.get("/alerts")
@pages.get("/analytics")
def index():
    route_path = "/" if request.path == "/dashboard" else request.path
    current = next((item for item in NAV if item[1] == route_path), NAV[0])
    return render_template(f"{current[0]}.html", page=current[0], title=current[2])


@pages.get("/report-figures/<path:filename>")
def report_figure(filename):
    """Serve read-only PNG/image figures directly from root `reports/` without copying."""
    reports_root = REPORTS_DIR.resolve()
    candidate = (reports_root / filename).resolve()
    if (
        not candidate.is_relative_to(reports_root)
        or candidate.suffix.lower() not in ALLOWED_FIGURE_SUFFIXES
        or not candidate.is_file()
    ):
        abort(404)
    rel = candidate.relative_to(reports_root).as_posix()
    response = send_from_directory(reports_root, rel)
    response.headers["Cache-Control"] = "public, max-age=300"
    return response


@api.before_request
def csrf():
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        token = request.headers.get("X-CSRF-Token", "")
        if not session.get("csrf_token") or not secrets.compare_digest(token, session["csrf_token"]):
            raise svc.AppError("Phiên làm việc đã thay đổi. Tải lại trang rồi thử lại.", 403)
        if not request.is_json:
            raise svc.AppError("Yêu cầu phải sử dụng JSON.", 415)


def body():
    value = request.get_json()
    if not isinstance(value, dict):
        raise svc.AppError("Nội dung JSON phải là một object.")
    return value


def ok(data, status=200):
    return jsonify(ok=True, data=data), status


def query_int(name, default, minimum, maximum):
    try:
        value = int(request.args.get(name, default))
    except (ValueError, TypeError):
        raise svc.AppError(f"{name} phải là số nguyên.")
    if not minimum <= value <= maximum:
        raise svc.AppError(f"{name} phải nằm trong [{minimum}, {maximum}].")
    return value


@api.get("/health")
def health():
    meta = svc.source_data()[2]
    return ok({
        "service": "RetailIQ",
        "gold_version": meta["gold_version"],
        "database": svc.db_status(),
        "model": meta["model_name"],
        "model_artifact": meta["model_artifact"],
        "feature_count": meta["feature_count"],
        "data_last_day": meta["data_last_day"],
        "forecast_origin": svc.demo_origin(),
        "valid_origins": meta["valid_origins"],
    })


@api.get("/dashboard")
def dashboard():
    return ok(svc.dashboard())


@api.get("/products")
def products():
    items = list(svc.source_data()[1])
    query = request.args.get("q", "").strip().lower()
    if query:
        items = [p for p in items if query in (p["sku"] + " " + (p["name"] or "")).lower()]
    category = request.args.get("activity", "all")
    if category not in {"all", "active", "inactive"}:
        raise svc.AppError("Bộ lọc hoạt động không hợp lệ.")
    if category != "all":
        items = [p for p in items if (p["last_30_units"] > 0) == (category == "active")]
    sort = request.args.get("sort", "rank")
    if sort not in {"rank", "sku", "name", "total_units", "last_30_units", "average_daily"}:
        raise svc.AppError("Trường sắp xếp không hợp lệ.")
    direction = request.args.get("direction", "asc")
    if direction not in {"asc", "desc"}:
        raise svc.AppError("Hướng sắp xếp không hợp lệ.")
    items.sort(key=lambda p: p[sort] or "" if sort == "name" else p[sort], reverse=direction == "desc")
    page, size = query_int("page", 1, 1, 10000), query_int("per_page", 10, 1, 50)
    return ok({"items": items[(page-1)*size:page*size], "total": len(items), "page": page, "per_page": size,
               "data_last_day": svc.source_data()[2]["data_last_day"]})


@api.get("/products/<sku>")
def product(sku):
    return ok(svc.check_sku(sku))


@api.get("/products/<sku>/sales")
def product_sales(sku):
    before = request.args.get("before")
    return ok(svc.sales_history(sku, query_int("days", 90, 7, 1000), before=before))


@api.get("/sales")
def sales():
    return ok(svc.sales_history(days=query_int("days", 90, 7, 1000)))


@api.post("/forecasts")
def forecast():
    payload = body()
    return ok(svc.run_forecast(payload.get("skus"), payload.get("origin", svc.demo_origin())))


@api.get("/forecasts/latest")
def forecast_latest():
    sku = request.args.get("sku")
    if sku:
        svc.check_sku(sku)
    items = svc.latest_forecasts()
    return ok(items.get(sku) if sku else list(items.values()))


@api.get("/inventory")
def inventory():
    return ok(svc.inventory_rows())


@api.get("/inventory/<sku>")
def inventory_detail(sku):
    svc.check_sku(sku)
    return ok(next(p for p in svc.inventory_rows() if p["sku"] == sku))


@api.post("/inventory/<sku>/movements")
def stock_movement(sku):
    movement, created = svc.record_movement(sku, body())
    return ok({"movement": movement, "created": created}, 201 if created else 200)


@api.put("/inventory/<sku>/settings")
def inventory_settings(sku):
    return ok(svc.update_settings(sku, body()))


@api.get("/stock-movements")
def movements():
    svc.require_db()
    sku = request.args.get("sku")
    query = select(StockMovement)
    if sku:
        svc.check_sku(sku)
        query = query.where(StockMovement.sku == sku)
    page, size = query_int("page", 1, 1, 10000), query_int("per_page", 20, 1, 100)
    count = db.session.scalar(select(db.func.count()).select_from(query.subquery()))
    rows = db.session.scalars(query.order_by(StockMovement.id.desc()).offset((page-1)*size).limit(size)).all()
    return ok({"items": [svc.movement_dict(m) for m in rows], "total": count, "page": page, "per_page": size})


@api.get("/replenishments")
def replenishments():
    return ok({"items": svc.replenishments(), "historical_demo": True, "origin": svc.demo_origin(),
               "assumption": "Kết hợp dự báo DemandCast v3.0_clean (v3_Direct_7D_Raw, 48 Gold features) và chính sách NB13 Seasonal Asymmetric ML ROP (Fill Rate 90,40% toàn kho, 94,66% Nhóm A, giảm 47,8% thiệt hại cháy hàng Nhóm A so với ML Base) với tồn kho trong MySQL."})


@api.get("/inventory-policy")
def inventory_policy():
    return ok(svc.inventory_policy())


@api.get("/model-metrics")
def model_metrics():
    return ok(svc.metrics())
