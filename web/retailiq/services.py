"""Read-only research adapters, cached inference and transactional stock operations."""
import hashlib
import json
import math
import threading
import time
from functools import lru_cache
from uuid import UUID

import numpy as np
import pandas as pd
from flask import current_app
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from . import ROOT, PROJECT_ROOT, GOLD_DIR, SILVER_DIR, CONFIGS_DIR, REPORTS_DIR, db, adapter_v3 as v3
from .models import (Product, Inventory, InventorySetting, StockMovement,
                     ForecastRun, ForecastResult, utcnow)


class AppError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


@lru_cache(maxsize=1)
def source_data():
    return v3.load_v3_source_data()


def bundle():
    return v3.forecast_service.load_v3_model_bundle()


def check_sku(sku):
    product = next((p for p in source_data()[1] if p["sku"] == sku), None)
    if product is None:
        raise AppError("SKU không nằm trong 50 sản phẩm mô hình đã huấn luyện.", 404)
    return product


def db_status(force=False):
    if not current_app.config["DATABASE_CONFIGURED"]:
        return {"ready": False, "reason": "Chưa cấu hình DATABASE_URL. Xem hướng dẫn MySQL trong README.", "engine": "MySQL"}
    cached = current_app.extensions.get("db_health")
    if not force and cached and time.monotonic() - cached[0] < 5:
        return cached[1]
    try:
        db.session.execute(text("SELECT 1"))
        # Detect missing schema / incomplete seed as well as a disconnected server.
        count = db.session.scalar(select(db.func.count()).select_from(Product))
        inventories = db.session.scalar(select(db.func.count()).select_from(Inventory))
        settings = db.session.scalar(select(db.func.count()).select_from(InventorySetting))
        for model in (StockMovement, ForecastRun, ForecastResult):
            db.session.execute(select(model).limit(0))
        ready = count == inventories == settings == 50
        state = {"ready": ready, "engine": "MySQL", "reason": None if ready else "Chạy flask --app app init-db và seed-data để khởi tạo đủ 50 SKU."}
    except SQLAlchemyError:
        db.session.rollback()
        state = {"ready": False, "engine": "MySQL", "reason": "Không kết nối được MySQL hoặc chưa có schema. Kiểm tra .env, init-db và seed-data."}
    current_app.extensions["db_health"] = (time.monotonic(), state)
    return state


def require_db():
    status = db_status()
    if not status["ready"]:
        raise AppError(status["reason"], 503)


@lru_cache(maxsize=1)
def source_hash():
    return v3.v3_source_hash()


def demo_origin():
    return v3.get_v3_demo_origin()


inference_lock = threading.Lock()
SIMULATION_PREFIX = "[SIMULATION] "


@lru_cache(maxsize=64)
def cached_prediction(skus, origin):
    with inference_lock:
        return v3.predict_v3_7_days(list(skus), origin)


def forecast_store():
    return current_app.extensions.setdefault("forecast_memory", {})


def run_forecast(skus, origin):
    if not isinstance(skus, list) or not 1 <= len(skus) <= 50 or any(not isinstance(s, str) for s in skus):
        raise AppError("skus phải là danh sách từ 1 đến 50 mã SKU.")
    if len(skus) != len(set(skus)):
        raise AppError("Danh sách SKU không được trùng lặp.")
    for sku in skus:
        check_sku(sku)
    try:
        parsed = pd.Timestamp(origin)
        if pd.isna(parsed) or not isinstance(origin, str) or parsed.date().isoformat() != origin:
            raise ValueError()
    except (ValueError, TypeError, OverflowError):
        raise AppError("Ngày bắt đầu phải theo định dạng YYYY-MM-DD.")
    valid_origins = v3.get_v3_valid_origins()
    if origin not in valid_origins:
        raise AppError(
            f"DemandCast v3 hỗ trợ 28 cửa sổ kiểm định từ {valid_origins[0]} đến {valid_origins[-1]} (mặc định {demo_origin()})."
        )
    try:
        prediction = cached_prediction(tuple(sorted(skus)), origin).copy()
    except ValueError as exc:
        raise AppError(str(exc)) from exc
    run = None
    persisted = False
    if db_status()["ready"]:
        try:
            run = ForecastRun(origin=parsed.date(), model_name=source_data()[2]["model_name"], source_hash=source_hash())
            db.session.add(run)
            db.session.flush()
            for row in prediction.itertuples(index=False):
                db.session.add(ForecastResult(run_id=run.id, sku=row.StockCode, date=row.Date.date(),
                                               horizon=int(row.Horizon), quantity=float(row.PredictedQuantity)))
            db.session.commit()
            persisted = True
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.warning("Forecast computed but MySQL persistence failed")
    results = []
    for sku in skus:
        prod = check_sku(sku)
        part = prediction[prediction.StockCode == sku].sort_values("Horizon")
        target_raw_7d = float(part["TargetRaw7D"].iloc[0]) if "TargetRaw7D" in part.columns and len(part) else None
        item = {"sku": sku, "name": prod["name"], "origin": origin,
                "end": part.Date.max().date().isoformat(), "total": float(part.PredictedQuantity.sum()),
                "target_raw": target_raw_7d,
                "abc_xyz_segment": prod.get("abc_xyz_segment"),
                "stability_tier": prod.get("stability_tier"),
                "weekly_cv": prod.get("weekly_cv"),
                "safety_stock_ml": prod.get("safety_stock_ml"),
                "rop_ml": prod.get("rop_ml"),
                "model": source_data()[2]["model_name"],
                "model_artifact": source_data()[2]["model_artifact"],
                "feature_count": source_data()[2]["feature_count"],
                "historical_demo": True,
                "data_last_day": source_data()[2]["data_last_day"], "persisted": persisted,
                "run_id": run.id if persisted else None,
                "days": [{"date": r.Date.date().isoformat(), "horizon": int(r.Horizon),
                          "quantity": float(r.PredictedQuantity)} for r in part.itertuples(index=False)]}
        forecast_store()[sku] = item
        results.append(item)
    return {"results": results, "persisted": persisted,
            "notice": None if persisted else "Kết quả chỉ lưu tạm trong phiên server vì MySQL chưa sẵn sàng; sẽ mất khi khởi động lại."}


def latest_forecasts():
    memory = dict(forecast_store())
    if db_status()["ready"]:
        # Rank runs BEFORE joining results to bound the query to 350 rows.
        latest = (select(ForecastResult.sku.label("sku"), db.func.max(ForecastResult.run_id).label("run_id"))
                  .join(ForecastRun).where(ForecastRun.source_hash == source_hash(),
                                          ForecastRun.origin == pd.Timestamp(demo_origin()).date())
                  .group_by(ForecastResult.sku).subquery())
        rows = db.session.execute(select(ForecastResult, ForecastRun)
                .join(ForecastRun).join(latest, (ForecastResult.sku == latest.c.sku) &
                                       (ForecastResult.run_id == latest.c.run_id))
                .order_by(ForecastResult.sku, ForecastResult.horizon)).all()
        grouped = {}
        for result, run in rows:
            item = grouped.setdefault(result.sku, {"sku": result.sku, "name": check_sku(result.sku)["name"],
                "origin": run.origin.isoformat(), "end": (pd.Timestamp(run.origin) + pd.Timedelta(days=6)).date().isoformat(),
                "model": run.model_name, "historical_demo": True, "data_last_day": source_data()[2]["data_last_day"],
                "persisted": True, "run_id": run.id, "days": [], "total": 0.0})
            item["days"].append({"date": result.date.isoformat(), "horizon": result.horizon, "quantity": result.quantity})
            item["total"] += result.quantity
        memory = {**grouped, **memory}
    return {sku: item for sku, item in memory.items() if len(item["days"]) == 7 and item["origin"] == demo_origin()}


def inventory_rows():
    require_db()
    rows = db.session.execute(select(Inventory, InventorySetting).join(InventorySetting, Inventory.sku == InventorySetting.sku)).all()
    # Provenance is retained in the immutable initial ledger entry; no separate
    # mutable flag can accidentally turn a simulated balance into real stock.
    origins = {}
    for sku, note in db.session.execute(select(StockMovement.sku, StockMovement.note)
                                        .where(StockMovement.kind == "initial").order_by(StockMovement.id)):
        origins.setdefault(sku, note.startswith(SIMULATION_PREFIX))
    result = []
    for stock, setting in rows:
        quantity = stock.quantity
        status = "uninitialized" if quantity is None else "out" if quantity == 0 else "low" if quantity <= setting.threshold else "healthy"
        result.append({**check_sku(stock.sku), "quantity": quantity, "threshold": setting.threshold,
                       "safety_stock": setting.safety_stock, "status": status,
                       "is_simulated": origins.get(stock.sku, False),
                       "data_label": "Dữ liệu mô phỏng" if origins.get(stock.sku, False) else "Người dùng nhập" if quantity is not None else "Chưa nhập tồn",
                       "updated_at": stock.updated_at.isoformat() + "Z"})
    return sorted(result, key=lambda p: p["rank"])


def integer(value, name, minimum=0):
    if type(value) is not int or not minimum <= value <= 100_000_000:
        raise AppError(f"{name} phải là số nguyên từ {minimum:,} đến 100,000,000.")
    return value


def movement_dict(m):
    return {"id": m.id, "sku": m.sku, "kind": m.kind, "delta": m.delta,
            "balance_after": m.balance_after, "note": m.note, "request_id": m.request_id,
            "is_simulated": m.note.startswith(SIMULATION_PREFIX),
            "created_at": m.created_at.isoformat() + "Z"}


def record_movement(sku, payload):
    check_sku(sku)
    kind = payload.get("kind")
    if kind not in {"initial", "receipt", "issue", "adjustment"}:
        raise AppError("Loại giao dịch không hợp lệ.")
    amount = integer(payload.get("quantity"), "Số lượng", 1 if kind in {"receipt", "issue"} else 0)
    note = payload.get("note", "")
    if not isinstance(note, str) or not 3 <= len(note.strip()) <= 500:
        raise AppError("Vui lòng nhập ghi chú từ 3 đến 500 ký tự.")
    simulated = payload.get("is_simulated", False)
    if type(simulated) is not bool:
        raise AppError("is_simulated phải là boolean.")
    if simulated and kind != "initial":
        raise AppError("Nguồn dữ liệu được xác định khi nhập tồn ban đầu.")
    note = note.strip()
    if simulated and not note.startswith(SIMULATION_PREFIX):
        note = SIMULATION_PREFIX + note
    if len(note) > 500:
        raise AppError("Ghi chú và nhãn mô phỏng không được vượt quá 500 ký tự.")
    token = payload.get("request_id")
    try:
        token = str(UUID(token))
    except (ValueError, TypeError, AttributeError):
        raise AppError("request_id phải là UUID hợp lệ để tránh giao dịch trùng.")
    require_db()
    # Serialize every operation on a SKU. The row is pre-created with NULL stock by seed.
    stock = db.session.scalar(select(Inventory).where(Inventory.sku == sku).with_for_update())
    if stock is None:
        raise AppError("SKU chưa khởi tạo trong MySQL; hãy chạy seed-data.", 409)
    initial_note = db.session.scalar(select(StockMovement.note).where(
        StockMovement.sku == sku, StockMovement.kind == "initial").order_by(StockMovement.id).limit(1))
    if initial_note and initial_note.startswith(SIMULATION_PREFIX) and not note.startswith(SIMULATION_PREFIX):
        note = SIMULATION_PREFIX + note
        if len(note) > 500:
            raise AppError("Ghi chú và nhãn mô phỏng không được vượt quá 500 ký tự.")
    previous = db.session.scalar(select(StockMovement).where(StockMovement.request_id == token))
    if previous:
        original_amount = previous.balance_after if previous.kind in {"initial", "adjustment"} else abs(previous.delta)
        if (previous.sku, previous.kind, original_amount, previous.note) != (sku, kind, amount, note.strip()):
            raise AppError("request_id đã được dùng cho nội dung giao dịch khác.", 409)
        db.session.rollback()  # release lock on an idempotent retry
        return movement_dict(previous), False
    if kind == "initial" and stock.quantity is not None:
        raise AppError("Đã có tồn kho ban đầu. Hãy dùng Điều chỉnh.", 409)
    if kind != "initial" and stock.quantity is None:
        raise AppError("Hãy nhập tồn kho ban đầu trước.", 409)
    before = stock.quantity or 0
    after = amount if kind in {"initial", "adjustment"} else before + (amount if kind == "receipt" else -amount)
    if after < 0:
        raise AppError("Số lượng xuất vượt tồn kho. Giao dịch không được ghi nhận.", 409)
    if after > 100_000_000:
        raise AppError("Tồn kho vượt giới hạn 100,000,000.")
    stock.quantity, stock.updated_at = after, utcnow()
    movement = StockMovement(sku=sku, kind=kind, delta=after - before, balance_after=after,
                             note=note.strip(), request_id=token)
    db.session.add(movement)
    db.session.commit()  # inventory and ledger succeed or roll back together
    return movement_dict(movement), True


def update_settings(sku, payload):
    check_sku(sku)
    threshold = integer(payload.get("threshold"), "Ngưỡng cảnh báo")
    safety = integer(payload.get("safety_stock"), "Tồn kho an toàn")
    require_db()
    row = db.session.scalar(select(InventorySetting).where(InventorySetting.sku == sku).with_for_update())
    if row is None:
        raise AppError("SKU chưa được seed vào MySQL.", 409)
    row.threshold, row.safety_stock = threshold, safety
    db.session.commit()
    return {"sku": sku, "threshold": threshold, "safety_stock": safety}


def replenishments():
    stocks = inventory_rows()
    forecasts = latest_forecasts()
    results = []
    for stock in stocks:
        forecast = forecasts.get(stock["sku"])
        missing = stock["quantity"] is None or forecast is None
        total = forecast["total"] if forecast else None
        suggested = None if missing else max(0, math.ceil(total + stock["safety_stock"] - stock["quantity"]))
        priority = "missing" if missing else "critical" if stock["quantity"] == 0 and suggested else "high" if stock["quantity"] < total else "medium" if suggested else "healthy"
        results.append({**stock, "forecast_7_days": total, "suggested_order": suggested, "priority": priority})
    return results


def sales_history(sku=None, days=90, before=None):
    frame = source_data()[0]
    if sku:
        check_sku(sku)
        frame = frame[frame.StockCode == sku]
    if before:
        cutoff = pd.Timestamp(before).normalize()
        frame = frame[frame.Date < cutoff]
    grouped = frame.groupby("Date").DailyQuantity.sum().tail(days)
    return [{"date": d.date().isoformat(), "quantity": int(q)} for d, q in grouped.items()]


def dashboard():
    daily, products, meta = source_data()
    top = sorted(products, key=lambda p: p["total_units"], reverse=True)
    forecasts = latest_forecasts()
    stocks = inventory_rows() if db_status()["ready"] else None
    alerts = [p for p in (stocks or []) if p["status"] in {"low", "out"}]
    total = int(daily.DailyQuantity.sum())
    share = sum(p["total_units"] for p in top[:5]) / total * 100
    acc = meta["accuracy_ladder"]
    inv = meta["inventory_impact"]
    return {"sku_count": len(products), "total_units": total,
            "start": daily.Date.min().date().isoformat(), "end": meta["data_last_day"],
            "stock_alert_count": len(alerts) if stocks is not None else None,
            "inventory_initialized": sum(p["quantity"] is not None for p in (stocks or [])),
            "inventory_simulated": sum(p["is_simulated"] for p in (stocks or [])),
            "forecast_7_total": sum(f["total"] for f in forecasts.values()) if len(forecasts) == 50 else None,
            "forecast_coverage": len(forecasts), "forecast_origin": demo_origin(),
            "gold_version": meta["gold_version"],
            "active_catalog_sku_count": meta["active_catalog_sku_count"],
            "class_a_sku_count": meta["class_a_sku_count"],
            "product_line_count": meta["product_line_count"],
            "top50_stability_counts": meta["top50_stability_counts"],
            "accuracy_ladder": acc, "inventory_impact": inv,
            "figures": v3.get_report_figures_catalog(),
            "trend": sales_history(days=90), "top_products": top[:5], "stock_alerts": alerts[:5],
            "insights": [
                f"DemandCast {meta['gold_version']} ({meta['model_name']}, 48 đặc trưng Gold) đạt {acc['total_store_pct']:.2f}% Total Store (XGB Raw {acc['xgb_raw_total_store_pct']:.1f}%), {acc['product_line_pct']:.2f}% trên {meta['product_line_count']} Product Lines và {acc['top50_pct']:.2f}% trên Top 50 Canonical SKUs.",
                f"NB13 Seasonal Asymmetric ML ROP đạt Fill Rate {inv['ml_fill_rate_pct']:.2f}% toàn kho (Nhóm A {inv['group_a_fill_rate_pct']:.2f}%), giảm {inv['group_a_stockout_reduction_vs_ml_pct']:.1f}% thiệt hại cháy hàng Nhóm A so với ML Base, giữ tồn kho cuối mùa £{inv['post_peak_end_inv_gbp']/1000:.1f}K.",
                f"Phân bổ ổn định NB11 cho Top 50 Canonical: AX {meta['top50_stability_counts']['AX']} · AY {meta['top50_stability_counts']['AY']} · AZ {meta['top50_stability_counts']['AZ']} SKU; 5 SKU dẫn đầu chiếm {share:.1f}% tổng lượng bán.",
                f"Đã có dự báo trực tiếp từ v3_direct_7d_best.json cho {len(forecasts)}/50 SKU tại cửa sổ {demo_origin()} – {meta['demo_window_end']}."],
            "database": db_status()}


def metrics():
    return v3.load_v3_metrics()


def inventory_policy():
    m = v3.load_v3_metrics()
    return {
        "policy": m["inventory_policy"],
        "overall_comparison": m["inventory_overall_comparison"],
        "summary": m["inventory_summary"],
        "rop_top50": m["rop_top50"],
        "figures": {k: v for k, v in m["figures"].items() if v["section"] == "inventory"},
    }
