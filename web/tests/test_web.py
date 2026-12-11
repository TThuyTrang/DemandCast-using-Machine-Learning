import hashlib
import json

from bs4 import BeautifulSoup
import numpy as np
import pandas as pd
import pytest

from conftest import csrf_headers
from forecast_service import FEATURE_COLS, load_v3_model_bundle, predict_v3_live_7d
from retailiq import CONFIGS_DIR, GOLD_DIR, PROJECT_ROOT, REPORTS_DIR, WEB_ROOT, create_app
from retailiq.adapter_v3 import REPORT_FIGURES, load_test_predictions_top50
from retailiq.services import bundle, demo_origin, source_data


@pytest.mark.parametrize("path", ["/", "/dashboard", "/products", "/forecast", "/inventory", "/alerts", "/analytics"])
def test_pages(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert b"RetailIQ" in response.data
    assert response.headers["Content-Security-Policy"].startswith("default-src 'self'")


@pytest.mark.parametrize(
    "path",
    [
        "/api/health",
        "/api/dashboard",
        "/api/products",
        "/api/model-metrics",
        "/api/inventory-policy",
        "/api/sales",
        "/api/forecasts/latest",
    ],
)
def test_read_apis(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert response.json["ok"] is True


def test_real_catalog_and_dashboard(client):
    daily, products, meta = source_data()
    result = client.get("/api/products?per_page=50").json["data"]
    rop_top50 = pd.read_csv(
        REPORTS_DIR / "v3_clean_benchmark/inventory/sku_rop_recommendations_top50.csv",
        dtype={"stock_code": str},
    )
    assert result["total"] == 50
    assert {p["sku"] for p in result["items"]} == set(rop_top50["stock_code"])
    assert all(p["name"] for p in result["items"])
    assert all(p["stability_tier"] in {"AX", "AY", "AZ"} for p in result["items"])

    dashboard = client.get("/api/dashboard").json["data"]
    assert dashboard["total_units"] == int(daily.DailyQuantity.sum())
    assert dashboard["end"] == "2011-12-09"
    assert dashboard["gold_version"] == "v3.0_clean"
    assert dashboard["active_catalog_sku_count"] == 3837
    assert dashboard["class_a_sku_count"] == 984
    assert dashboard["top50_stability_counts"] == {"AX": 14, "AY": 30, "AZ": 6}
    assert dashboard["forecast_7_total"] is None
    assert dashboard["stock_alert_count"] is None
    assert dashboard["database"]["engine"] == "MySQL"
    assert meta["feature_count"] == 48


def test_search_sort_and_pagination(client):
    result = client.get("/api/products?q=85123A").json["data"]
    assert result["total"] == 1 and result["items"][0]["sku"] == "85123A"
    by_name = client.get("/api/products?q=WHITE").json["data"]
    assert by_name["total"] > 0
    first = client.get("/api/products?sort=total_units&direction=desc&per_page=5").json["data"]
    second = client.get("/api/products?sort=total_units&direction=desc&per_page=5&page=2").json["data"]
    assert len(first["items"]) == len(second["items"]) == 5
    assert not {p["sku"] for p in first["items"]} & {p["sku"] for p in second["items"]}
    assert first["items"][0]["total_units"] >= first["items"][-1]["total_units"]


@pytest.mark.parametrize("query", ["page=0", "per_page=51", "page=abc", "sort=untrusted", "direction=up", "activity=bad"])
def test_invalid_product_parameters(client, query):
    assert client.get("/api/products?" + query).status_code == 400


def test_forecast_matches_v3_champion_model_and_parquet(client):
    skus = ["21212", "85123A"]
    origin = demo_origin()
    assert origin == "2011-12-03"

    response = client.post("/api/forecasts", json={"skus": skus, "origin": origin}, headers=csrf_headers(client))
    assert response.status_code == 200
    actual = response.json["data"]
    expected = predict_v3_live_7d(skus, origin)
    preds_pq = load_test_predictions_top50()
    origin_date = pd.Timestamp(origin) - pd.Timedelta(days=1)

    for result in actual["results"]:
        rows = expected[expected.StockCode == result["sku"]]
        pq_row = preds_pq[(preds_pq["stock_code"] == result["sku"]) & (preds_pq["date"] == origin_date)].iloc[0]
        assert len(result["days"]) == 7
        assert [d["date"] for d in result["days"]] == list(pd.date_range(origin, periods=7).strftime("%Y-%m-%d"))
        np.testing.assert_allclose([d["quantity"] for d in result["days"]], rows.PredictedQuantity, rtol=1e-12, atol=1e-10)
        assert result["total"] == pytest.approx(float(pq_row["pred_v3_raw"]), rel=1e-5, abs=1e-3)
        assert result["feature_count"] == 48
        assert result["historical_demo"] is True and result["persisted"] is False

    assert actual["notice"]
    latest = client.get("/api/forecasts/latest?sku=21212").json["data"]
    assert latest["sku"] == "21212"
    dashboard = client.get("/api/dashboard").json["data"]
    assert dashboard["forecast_coverage"] == 2 and dashboard["forecast_7_total"] is None


def test_all_50_sku_forecasts(client):
    skus = [p["sku"] for p in source_data()[1]]
    response = client.post("/api/forecasts", json={"skus": skus}, headers=csrf_headers(client))
    assert response.status_code == 200
    forecasts = response.json["data"]["results"]
    assert len(forecasts) == 50 and sum(len(f["days"]) for f in forecasts) == 350
    assert all(np.isfinite(d["quantity"]) and d["quantity"] >= 0 for f in forecasts for d in f["days"])
    dashboard = client.get("/api/dashboard").json["data"]
    assert dashboard["forecast_coverage"] == 50
    assert dashboard["forecast_7_total"] == pytest.approx(sum(f["total"] for f in forecasts))


@pytest.mark.parametrize(
    "payload,status",
    [
        ({"skus": ["BAD"]}, 404),
        ({"skus": []}, 400),
        ({"skus": ["21212", "21212"]}, 400),
        ({"skus": "21212"}, 400),
        ({"skus": [None]}, 400),
        ({"skus": ["21212"], "origin": "2026-11-06"}, 400),
        ({"skus": ["21212"], "origin": "2011-12-10"}, 400),
        ({"skus": ["21212"], "origin": "2011-10-01"}, 400),
        ({"skus": ["21212"], "origin": "invalid-date"}, 400),
        ({"skus": ["21212"], "origin": None}, 400),
    ],
)
def test_bad_forecast_input(client, payload, status):
    response = client.post("/api/forecasts", json=payload, headers=csrf_headers(client))
    assert response.status_code == status and response.json["error"]["message"]


def test_v3_model_bundle_and_48_features():
    model, meta = bundle()
    model2, meta2 = load_v3_model_bundle()
    assert model is model2
    assert meta["model_name"] == "v3_Direct_7D_Raw"
    assert meta["feature_count"] == 48
    assert meta2["features"] == FEATURE_COLS


def test_missing_mysql_is_explicit(client):
    for path in ["/api/inventory", "/api/inventory/21212", "/api/replenishments", "/api/stock-movements"]:
        response = client.get(path)
        assert response.status_code == 503 and "DATABASE_URL" in response.json["error"]["message"]


@pytest.mark.parametrize("quantity", [-1, 1.5, True, "10", 100000001])
def test_stock_quantity_validation_before_database(client, quantity):
    response = client.post(
        "/api/inventory/21212/movements",
        json={"kind": "receipt", "quantity": quantity, "note": "Test stock", "request_id": "f5e13b64-a658-4259-9c2c-7804e626150c"},
        headers=csrf_headers(client),
    )
    assert response.status_code == 400


def test_csrf_and_unknown_sku(client):
    assert client.post("/api/forecasts", json={"skus": ["21212"]}).status_code == 403
    assert client.get("/api/products/INVALID").status_code == 404
    assert client.post("/api/forecasts", json=[], headers=csrf_headers(client)).status_code == 400


def test_metrics_and_nb04_nb13_reports_loaded(client):
    data = client.get("/api/model-metrics").json["data"]
    assert len(data["comparison"]) >= 6
    assert any(r["Model"] == "v3_Direct_7D_Raw" and r["ChosenByValidation"] for r in data["comparison"])
    assert any(r["Model"] == "XGB_Tweedie_7D_Raw" and r["TotalStore_Accuracy_Test"] == pytest.approx(86.4) for r in data["comparison"])
    assert len(data["ladder"]) == 12
    assert len(data["abc_xyz"]) == 9
    assert len(data["ablation_global_v4"]) > 0
    assert len(data["calibration_v4"]) > 0
    assert len(data["sku_frontier"]) > 0
    assert len(data["top50_stability"]) == 50
    assert data["top50_stability_counts"] == {"AX": 14, "AY": 30, "AZ": 6}
    assert len(data["exogenous_ablation"]) > 0
    assert len(data["exogenous_drop_one"]) > 0

    inv = client.get("/api/inventory-policy").json["data"]
    assert inv["summary"]["ml_fill_rate_pct"] == pytest.approx(90.40)
    assert inv["summary"]["group_a_fill_rate_pct"] == pytest.approx(94.66)
    assert inv["summary"]["group_a_stockout_reduction_vs_ml_pct"] == pytest.approx(47.8)
    assert inv["summary"]["post_peak_end_inv_gbp"] == pytest.approx(385249.26)
    assert len(inv["overall_comparison"]) == 9
    assert len(inv["policy"]) == 10
    assert len(inv["rop_top50"]) == 50


def test_dynamic_report_figures_served_and_safe(client):
    # Verify all 13 configured report figures return HTTP 200 PNG
    assert len(REPORT_FIGURES) == 13
    for info in REPORT_FIGURES.values():
        resp = client.get(f"/report-figures/{info['rel_path']}")
        assert resp.status_code == 200, info["rel_path"]
        assert resp.mimetype == "image/png"
        assert len(resp.data) > 1000

    # Verify every <img> pointing to /report-figures/ in HTML pages resolves to 200
    for page in ["/", "/dashboard", "/analytics", "/inventory", "/alerts"]:
        soup = BeautifulSoup(client.get(page).get_data(as_text=True), "html.parser")
        for img in soup.select('img[src^="/report-figures/"]'):
            res = client.get(img["src"])
            assert res.status_code == 200, f"{page} -> {img['src']}"

    # Path traversal & non-image files must be rejected with 404
    assert client.get("/report-figures/../pyproject.toml").status_code == 404
    assert client.get("/report-figures/v3_clean_benchmark/comparison/model_comparison_summary.csv").status_code == 404


def test_never_uses_sqlite():
    with pytest.raises(ValueError, match="requires MySQL"):
        create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})


def test_cli_refuses_unconfigured_database(app):
    runner = app.test_cli_runner()
    assert runner.invoke(args=["init-db"]).exit_code != 0
    assert runner.invoke(args=["seed-data"]).exit_code != 0


def test_root_gold_artifacts_sha256_intact():
    # Ensure no duplicated legacy directories remain under web/
    for legacy_dir in ("data", "models", "reports", "verification"):
        assert not (WEB_ROOT / legacy_dir).exists(), f"Legacy directory still exists: web/{legacy_dir}"
    assert GOLD_DIR == PROJECT_ROOT / "data" / "3_gold"
    assert CONFIGS_DIR == PROJECT_ROOT / "configs"
    assert REPORTS_DIR == PROJECT_ROOT / "reports"

    gold_meta = json.loads((GOLD_DIR / "gold_metadata.json").read_text(encoding="utf-8"))
    for key, info in gold_meta["output_artifacts_sha256"].items():
        artifact_path = PROJECT_ROOT / info["file"]
        assert artifact_path.is_file(), f"Missing Gold artifact: {artifact_path}"
        digest = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
        assert digest == info["sha256"], f"SHA-256 mismatch for {key}: {artifact_path}"


def test_local_frontend_dependencies(client):
    for path in [
        "css/app.css",
        "css/polish.css",
        "js/app.js",
        "js/theme.js",
        "vendor/bootstrap.min.css",
        "vendor/bootstrap.bundle.min.js",
        "vendor/chart.umd.js",
        "favicon.svg",
    ]:
        assert client.get("/static/" + path).status_code == 200
    assert client.get("/static/js/app.js").mimetype == "text/javascript"
    assert client.get("/static/css/app.css").mimetype == "text/css"
