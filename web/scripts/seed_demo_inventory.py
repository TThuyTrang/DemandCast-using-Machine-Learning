"""Seed simulated opening balances and missing demo forecasts for RetailIQ."""
import argparse
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import inspect, select
from sqlalchemy.orm import scoped_session, sessionmaker

from retailiq import create_app, db
from retailiq import services
from retailiq.models import Inventory, InventorySetting
from scripts.backup_mysql import export_backup
from scripts.verify_mysql_setup import safe_error

SEED = 20261207
PROTECTED_SKU = "21212"


def scenarios(catalog):
    skus = sorted(set(catalog) - {PROTECTED_SKU})
    random.Random(SEED).shuffle(skus)
    profiles = ["healthy"] * 16 + ["medium"] * 11 + ["high"] * 11 + ["critical"] * 11
    return dict(zip(skus, profiles, strict=True))


def opening_balance(sku, profile, forecast, threshold, safety):
    rng = random.Random(f"{SEED}:{sku}")
    create_settings = threshold == safety == 0
    if create_settings:
        safety = max(4, math.ceil(forecast * rng.uniform(0.20, 0.35)))
        threshold = max(safety, math.ceil(forecast * 0.60))
    if profile == "healthy":
        quantity = max(threshold + 1, math.ceil(forecast + safety + rng.uniform(0.10, 0.30) * max(1, forecast)))
    elif profile == "medium":
        quantity = math.ceil(forecast + safety * rng.uniform(0.15, 0.45))
    elif profile == "high":
        quantity = max(1, min(safety - 1, math.floor(forecast * rng.uniform(0.20, 0.45))))
    else:
        quantity = 0
    return quantity, threshold, safety, create_settings


def seed(apply, backup_path):
    if not services.db_status(force=True)["ready"]:
        raise RuntimeError("MySQL chưa có đủ bảng và dữ liệu. Xem init-db và seed-data trong README.")
    with db.engine.connect() as connection:
        inspector = inspect(connection)
        if any(inspector.get_table_options(name).get("mysql_engine") != "InnoDB"
               for name in db.metadata.tables):
            raise RuntimeError("Seed yêu cầu cả 7 bảng dùng InnoDB.")
        connection.rollback()
        original = db.session
        session = scoped_session(sessionmaker(bind=connection, join_transaction_mode="create_savepoint"))
        outer = connection.begin()
        db.session = session
        try:
            profiles = scenarios(p["sku"] for p in services.source_data()[1])
            stocks = select(Inventory).order_by(Inventory.sku)
            settings = select(InventorySetting).order_by(InventorySetting.sku)
            if apply:
                stocks, settings = stocks.with_for_update(), settings.with_for_update()
            quantities = {r.sku: r.quantity for r in session.scalars(stocks)}
            settings_by_sku = {r.sku: (r.threshold, r.safety_stock) for r in session.scalars(settings)}
            allowed = {*profiles, PROTECTED_SKU}
            if set(quantities) != allowed or set(settings_by_sku) != allowed:
                raise RuntimeError("Danh mục tồn kho không khớp 50 SKU huấn luyện.")
            candidates = sorted(sku for sku in profiles if quantities[sku] is None)
            existing = services.latest_forecasts()
            missing = sorted(set(profiles) - set(existing))
            need_prediction = sorted(set(candidates) - set(existing))
            origin = services.demo_origin()
            totals = {sku: row["total"] for sku, row in existing.items()}
            if need_prediction:
                forecast = services.cached_prediction(tuple(need_prediction), origin)
                totals.update(forecast.groupby("StockCode").PredictedQuantity.sum().to_dict())
            summary = {
                "seed": SEED, "mode": "apply" if apply else "preview",
                "opening_balances": len(candidates), "missing_forecasts": len(missing),
                "opening_profiles": dict(Counter(profiles[sku] for sku in candidates)),
                "protected_sku": PROTECTED_SKU,
            }
            if apply and (candidates or missing):
                summary["backup"] = str(export_backup(backup_path))
                if missing and not services.run_forecast(missing, origin)["persisted"]:
                    raise RuntimeError("Không lưu được dự báo minh họa; hủy cả đợt seed.")
                for sku in candidates:
                    amount, threshold, safety, create_settings = opening_balance(
                        sku, profiles[sku], totals[sku], *settings_by_sku[sku])
                    if create_settings:
                        services.update_settings(sku, {"threshold": threshold, "safety_stock": safety})
                    services.record_movement(sku, {
                        "kind": "initial", "quantity": amount, "is_simulated": True,
                        "note": f"Số dư mở đầu phục vụ demo; seed {SEED}.",
                        "request_id": str(uuid5(NAMESPACE_URL, f"retailiq:demo-inventory:{SEED}:{sku}")),
                    })
                session.remove()
                outer.commit()
            return summary
        finally:
            session.remove()
            if outer.is_active:
                outer.rollback()
            db.session = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Ghi dữ liệu mô phỏng vào MySQL.")
    parser.add_argument("--backup", type=Path, help="Tệp SQL mới để sao lưu trước khi ghi.")
    args = parser.parse_args()
    if args.apply and not args.backup:
        parser.error("--apply cần --backup <tệp SQL mới>")
    try:
        with create_app().app_context():
            print(json.dumps(seed(args.apply, args.backup), ensure_ascii=False, indent=2))
    except (RuntimeError, ValueError, FileExistsError, services.AppError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Lỗi seed: {safe_error(exc)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
