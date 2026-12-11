"""Inspect/setup the configured MySQL database without printing credentials."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sqlalchemy import inspect, select, text
from retailiq import create_app, db
from retailiq.models import Inventory, InventorySetting, StockMovement


def safe_error(exc):
    original = getattr(exc, "orig", exc)
    args = getattr(original, "args", ())
    return {"type": type(exc).__name__,
            "database_code": args[0] if args and isinstance(args[0], int) else None}


def snapshot():
    names = inspect(db.engine).get_table_names()
    counts = {}
    for name in sorted(db.metadata.tables):
        if name in names:
            counts[name] = db.session.scalar(select(db.func.count()).select_from(db.metadata.tables[name]))
    balances = []
    if "inventory" in names and "inventory_settings" in names:
        balances = [list(row) for row in db.session.execute(
            select(Inventory.sku, Inventory.quantity, InventorySetting.threshold, InventorySetting.safety_stock)
            .join(InventorySetting, Inventory.sku == InventorySetting.sku).order_by(Inventory.sku))]
    collations = [dict(row) for row in db.session.execute(text(
        "SELECT TABLE_NAME, COLUMN_NAME, COLLATION_NAME FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = DATABASE() AND COLUMN_NAME = 'sku' ORDER BY TABLE_NAME"
    )).mappings()]
    return {"counts": counts, "sku_collations": collations,
            "balances_sha256": hashlib.sha256(json.dumps(balances).encode()).hexdigest(),
            "initialized_inventory": sum(row[1] is not None for row in balances)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--initialize", action="store_true")
    parser.add_argument("--align-empty-schema", action="store_true")
    parser.add_argument("--upgrade-forecast-precision", action="store_true")
    parser.add_argument("--output", type=Path, help="Optional JSON report path.")
    args = parser.parse_args()
    report = {"database": "retailiq", "connection": "FAIL"}
    try:
        app = create_app()
        with app.app_context():
            if not app.config["DATABASE_CONFIGURED"] or db.engine.url.database != "retailiq":
                raise RuntimeError("Expected configured retailiq database")
            report["server_version"] = db.session.scalar(text("SELECT VERSION()"))
            report["connection"] = "PASS"
            report["before"] = snapshot()
            if args.upgrade_forecast_precision:
                columns = inspect(db.engine).get_columns("forecast_results")
                quantity = next(col for col in columns if col["name"] == "quantity")
                if str(quantity["type"]).upper() != "DOUBLE":
                    db.session.execute(text("ALTER TABLE forecast_results MODIFY COLUMN quantity DOUBLE NOT NULL"))
                    db.session.commit()
                report["forecast_precision"] = "DOUBLE"
            if args.align_empty_schema:
                # Repair only tables created by the first unsuccessful create_all.
                # No data conversion or FK alteration is attempted on a populated schema.
                counts = report["before"]["counts"]
                if not set(inspect(db.engine).get_table_names()).issubset({"products", "forecast_runs"}) or any(counts.values()):
                    raise RuntimeError("Alignment requires empty, partially created RetailIQ root tables")
                for name in counts:
                    db.session.execute(text(f"ALTER TABLE `{name}` CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                db.session.commit()
                report["alignment"] = "PASS: empty root tables, no drop"
            if args.initialize:
                runner = app.test_cli_runner()
                for command in ["init-db", "seed-data", "seed-data"]:
                    result = runner.invoke(args=[command])
                    if result.exit_code:
                        report[command] = "FAIL"
                        raise result.exception or RuntimeError("CLI failed")
                    report.setdefault("commands", []).append({"command": command, "status": "PASS"})
                report["after"] = snapshot()
                report["tables"] = {name: inspect(db.engine).get_table_options(name).get("mysql_engine")
                                    for name in sorted(db.metadata.tables)}
            report["status"] = "PASS"
    except Exception as exc:
        report["status"] = "FAIL"
        report["error"] = safe_error(exc)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output and report["status"] == "PASS":
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
