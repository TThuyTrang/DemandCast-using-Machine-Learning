"""Verify the complete demo from a fresh Flask app using read-only requests."""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from retailiq import create_app
from scripts.verify_mysql_setup import safe_error


def verify():
    pages = ("/", "/dashboard", "/products", "/forecast", "/inventory", "/alerts", "/analytics")
    with create_app({"TESTING": True}).test_client() as client:
        for page in pages:
            assert client.get(page).status_code == 200, page

        def get(route):
            response = client.get("/api/" + route)
            assert response.status_code == 200 and response.json["ok"], route
            return response.json["data"]

        assert get("health")["database"]["ready"]
        dashboard = get("dashboard")
        assert dashboard["sku_count"] == dashboard["inventory_initialized"] == dashboard["forecast_coverage"] == 50
        assert dashboard["inventory_simulated"] == 50
        assert dashboard["total_units"] == 1564597
        assert math.isfinite(dashboard["forecast_7_total"])
        catalog = {p["sku"] for p in get("products?per_page=50")["items"]}
        assert len(catalog) == 50
        assert get("products?q=85123A")["items"][0]["sku"] == "85123A"
        assert len(get("sales?days=30")) == 30
        forecasts = {row["sku"]: row for row in get("forecasts/latest")}
        inventory = {row["sku"]: row for row in get("inventory")}
        alerts = {row["sku"]: row for row in get("replenishments")["items"]}
        assert forecasts.keys() == inventory.keys() == alerts.keys() == catalog
        for sku, stock in inventory.items():
            forecast = forecasts[sku]
            assert forecast["persisted"] and forecast["origin"] == "2011-12-03", sku
            assert [day["horizon"] for day in forecast["days"]] == list(range(1, 8)), sku
            assert all(math.isfinite(day["quantity"]) and day["quantity"] >= 0 for day in forecast["days"]), sku
            assert stock["is_simulated"] and 0 <= stock["quantity"] and 0 < stock["safety_stock"], sku
            total = math.fsum(day["quantity"] for day in forecast["days"])
            assert math.isclose(total, alerts[sku]["forecast_7_days"], abs_tol=1e-10), sku
            amount = math.ceil(max(0, alerts[sku]["forecast_7_days"] + stock["safety_stock"] - stock["quantity"]))
            assert alerts[sku]["suggested_order"] == amount, sku
            expected = ("critical" if stock["quantity"] == 0 and amount > 0 else
                        "high" if stock["quantity"] < total else "medium" if amount else "healthy")
            assert alerts[sku]["priority"] == expected, sku
        priority = Counter(a["priority"] for a in alerts.values())
        assert set(priority) == {"healthy", "medium", "high", "critical"}, priority
        assert dashboard["stock_alert_count"] == sum(p["status"] in {"low", "out"} for p in inventory.values())
        assert math.isclose(dashboard["forecast_7_total"], sum(f["total"] for f in forecasts.values()))
        protected = inventory["21212"]
        assert (protected["quantity"], protected["threshold"], protected["safety_stock"]) == (630, 80, 50)
        old_ledger = get("stock-movements?sku=21212")
        assert sum(row["delta"] for row in old_ledger["items"]) == 630 and old_ledger["total"] == 5
        metrics = get("model-metrics")["comparison"]
        assert len(metrics) >= 5 and any(row["Model"] == "v3_Direct_7D_Raw" and row["ChosenByValidation"]
                                         for row in metrics)
        return {
            "status": "PASS", "pages": list(pages), "skus": len(catalog),
            "simulated": dashboard["inventory_simulated"], "forecast_rows": 7 * len(forecasts),
            "recommendations_checked": len(alerts), "priorities": dict(priority),
            "inventory_statuses": dict(Counter(row["status"] for row in inventory.values())),
            "dashboard_stock_alert_count": dashboard["stock_alert_count"],
            "suggested_units": sum(a["suggested_order"] for a in alerts.values()),
            "sku_21212": {"quantity": 630, "threshold": 80, "safety_stock": 50,
                          "suggested_order": alerts["21212"]["suggested_order"]},
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = json.dumps(verify(), ensure_ascii=False, indent=2)
        print(report)
        if args.output:
            args.output.write_text(report + "\n", encoding="utf-8")
    except AssertionError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"FAIL: {safe_error(exc)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
