"""DemandCast v3.0_clean & NB01-NB13 Read-Only root adapter.

Reads directly from the project root (`data/3_gold/`, `data/2_silver/`, `configs/`,
`reports/`, `notebooks/`) strictly in Read-Only mode without duplicating artifacts
into `web/`.
"""
from __future__ import annotations

import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

WEB_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = WEB_ROOT.parent
GOLD_DIR = PROJECT_ROOT / "data" / "3_gold"
SILVER_DIR = PROJECT_ROOT / "data" / "2_silver"
CONFIGS_DIR = PROJECT_ROOT / "configs"
REPORTS_DIR = PROJECT_ROOT / "reports"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

if str(WEB_ROOT) not in sys.path:
    sys.path.insert(0, str(WEB_ROOT))

import forecast_service  # noqa: E402

# Core Gold & Config artifacts (Read-Only)
GOLD_PATH = GOLD_DIR / "gold_sku_daily.parquet"
GOLD_METADATA_PATH = GOLD_DIR / "gold_metadata.json"
GOLD_THRESHOLDS_PATH = CONFIGS_DIR / "gold_feature_thresholds.json"
SILVER_THRESHOLDS_PATH = CONFIGS_DIR / "silver_b2b_thresholds.json"

# NB04-NB08 Production & Benchmark artifacts (Read-Only)
V3_BENCHMARK_DIR = REPORTS_DIR / "v3_clean_benchmark"
V3_PROD_DIR = V3_BENCHMARK_DIR / "v3_production"
PRED_PATH = V3_PROD_DIR / "v3_production_test_predictions.parquet"
LADDER_PATH = V3_PROD_DIR / "v3_4tier_accuracy_ladder.csv"
ABC_XYZ_PATH = V3_PROD_DIR / "v3_abc_xyz_breakdown.csv"
DIRECT_GEN_PATH = V3_PROD_DIR / "v3_direct_generalization.csv"
FEAT_IMP_PATH = V3_PROD_DIR / "v3_feature_importance.csv"
CHAMPION_META_PATH = V3_PROD_DIR / "v3_champion_selection.json"
MODEL_JSON_PATH = V3_PROD_DIR / "models" / "v3_direct_7d_best.json"

COMPARISON_PATH = V3_BENCHMARK_DIR / "comparison" / "model_comparison_summary.csv"
LR_METRICS_PATH = V3_BENCHMARK_DIR / "lr" / "lr_metrics.csv"
RF_METRICS_PATH = V3_BENCHMARK_DIR / "rf" / "rf_metrics.csv"
XGB_METRICS_PATH = V3_BENCHMARK_DIR / "xgb" / "xgb_metrics.csv"

# NB09-NB12 Scientific Verification artifacts (Read-Only)
ABLATION_V4_PATH = REPORTS_DIR / "ablation_global_v4_pilot" / "ablation_global_lgbm_vs_catboost.csv"
CALIBRATION_V4_PATH = REPORTS_DIR / "v4_calibration_experiment" / "v4_calibration_comparison.csv"
SKU_FRONTIER_PATH = REPORTS_DIR / "v3_sku_frontier" / "sku_accuracy_frontier_summary.csv"
TOP50_STABILITY_PATH = REPORTS_DIR / "v3_sku_frontier" / "top50_stability_ax_ay_az.csv"
EXOG_ABLATION_PATH = REPORTS_DIR / "v3_exogenous_ablation" / "exogenous_ablation_results.csv"
EXOG_DROP_ONE_PATH = REPORTS_DIR / "v3_exogenous_ablation" / "exogenous_drop_one_summary.csv"

# NB13 Inventory & Dynamic ROP artifacts (Read-Only)
INV_DIR = V3_BENCHMARK_DIR / "inventory"
INV_POLICY_PATH = INV_DIR / "inventory_policy_by_abc_xyz.csv"
INV_OVERALL_PATH = INV_DIR / "inventory_overall_comparison.csv"
ROP_TOP50_PATH = INV_DIR / "sku_rop_recommendations_top50.csv"

MODEL_NAME = "v3_Direct_7D_Raw"
GOLD_COLUMNS = [
    "stock_code",
    "date",
    "clean_description",
    "product_line",
    "quantity_raw",
    "avg_unit_price",
    "abc_class",
    "xyz_class",
    "abc_xyz_segment",
    "is_active_retail_sku",
    "is_top50_canonical",
    "split",
]

REPORT_FIGURES: dict[str, dict[str, str]] = {
    "wape_comparison": {
        "rel_path": "v3_clean_benchmark/comparison/01_wape_accuracy_comparison.png",
        "title": "So sánh WAPE & Accuracy giữa các mô hình (NB07)",
        "section": "benchmark",
    },
    "store_trajectory": {
        "rel_path": "v3_clean_benchmark/comparison/03_all_models_store_trajectory.png",
        "title": "Quỹ đạo dự báo tổng cửa hàng 7D các mô hình (NB07)",
        "section": "benchmark",
    },
    "accuracy_ladder": {
        "rel_path": "v3_clean_benchmark/v3_production/figures/05_v3_4tier_accuracy_ladder.png",
        "title": "Thang đo độ chính xác 4 cấp DemandCast v3 (NB08)",
        "section": "benchmark",
    },
    "abc_xyz_heatmap": {
        "rel_path": "v3_clean_benchmark/v3_production/figures/06_v3_abc_xyz_heatmap.png",
        "title": "Bản đồ nhiệt độ chính xác theo ma trận ABC-XYZ (NB08)",
        "section": "benchmark",
    },
    "global_lgbm_vs_catboost": {
        "rel_path": "ablation_global_v4_pilot/01_v3_vs_global_lgbm_catboost_wape.png",
        "title": "Ablation Global LightGBM vs CatBoost vs v3 (NB09)",
        "section": "scientific",
    },
    "bias_decomposition": {
        "rel_path": "v4_calibration_experiment/01_v3_bias_decomposition.png",
        "title": "Phân rã độ lệch dự báo DemandCast v3 (NB10)",
        "section": "scientific",
    },
    "calibration_before_after": {
        "rel_path": "v4_calibration_experiment/03_before_vs_after_calibration_wape_bias.png",
        "title": "Trước & sau hiệu chuẩn Bias v4 (NB10)",
        "section": "scientific",
    },
    "temporal_frontier": {
        "rel_path": "v3_sku_frontier/01_temporal_aggregation_accuracy_curve.png",
        "title": "Đường cong độ chính xác đa chân trời 7D → 14D → 28D (NB11)",
        "section": "scientific",
    },
    "exog_ablation_wape_bias": {
        "rel_path": "v3_exogenous_ablation/01_exog_ablation_wape_bias.png",
        "title": "Kiểm chứng đặc trưng ngoại sinh: WAPE & Bias (NB12)",
        "section": "scientific",
    },
    "exog_feature_gain": {
        "rel_path": "v3_exogenous_ablation/02_exog_feature_gain_ranking.png",
        "title": "Xếp hạng mức đóng góp (Gain) đặc trưng ngoại sinh (NB12)",
        "section": "scientific",
    },
    "inv_tradeoff": {
        "rel_path": "v3_clean_benchmark/inventory/figures/01_fill_rate_vs_inventory_tradeoff.png",
        "title": "Đánh đổi Fill Rate vs Giá trị tồn kho cuối mùa (NB13)",
        "section": "inventory",
    },
    "inv_abc_xyz_sl": {
        "rel_path": "v3_clean_benchmark/inventory/figures/02_abc_xyz_service_level_achieved.png",
        "title": "Mức phục vụ đạt được theo phân khúc ABC-XYZ (NB13)",
        "section": "inventory",
    },
    "inv_top3_simulation": {
        "rel_path": "v3_clean_benchmark/inventory/figures/03_top3_skus_inventory_simulation.png",
        "title": "Mô phỏng vận hành tồn kho & ROP cho Top 3 SKU (NB13)",
        "section": "inventory",
    },
}


def _records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.to_json(orient="records", force_ascii=False))


def _ensure_exists(path: Path) -> Path:
    if not path.is_file():
        raise FileNotFoundError(f"Thiếu tệp dữ liệu DemandCast v3: {path}")
    return path


@lru_cache(maxsize=1)
def load_gold_metadata() -> dict:
    with _ensure_exists(GOLD_METADATA_PATH).open("r", encoding="utf-8") as stream:
        return json.load(stream)


@lru_cache(maxsize=1)
def load_champion_selection() -> dict:
    with _ensure_exists(CHAMPION_META_PATH).open("r", encoding="utf-8") as stream:
        return json.load(stream)


@lru_cache(maxsize=1)
def load_rop_top50() -> pd.DataFrame:
    df = pd.read_csv(_ensure_exists(ROP_TOP50_PATH), dtype={"stock_code": str, "product_line": str})
    df["stock_code"] = df["stock_code"].astype(str)
    return df


@lru_cache(maxsize=1)
def load_rop_map() -> dict[str, dict]:
    df = load_rop_top50()
    return {row["stock_code"]: row for row in _records(df)}


@lru_cache(maxsize=1)
def load_top50_stability() -> pd.DataFrame:
    df = pd.read_csv(_ensure_exists(TOP50_STABILITY_PATH), dtype={"stock_code": str})
    df["stock_code"] = df["stock_code"].astype(str)
    return df


@lru_cache(maxsize=1)
def load_test_predictions_top50() -> pd.DataFrame:
    df = pd.read_parquet(
        _ensure_exists(PRED_PATH),
        filters=[("is_top50_canonical", "==", True)],
    )
    df["stock_code"] = df["stock_code"].astype(str)
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    return df.sort_values(["stock_code", "date"]).reset_index(drop=True)


@lru_cache(maxsize=1)
def get_v3_valid_origins() -> tuple[str, ...]:
    """Forecast window start dates (t+1) corresponding to the 28 test origins (t)."""
    return forecast_service.get_valid_origins()


def get_v3_demo_origin() -> str:
    """Default 7-day forecast start date: 2011-12-03 (window 2011-12-03..2011-12-09)."""
    return get_v3_valid_origins()[-1]


@lru_cache(maxsize=1)
def list_notebooks_v3() -> list[dict]:
    """Return the 13 standardized DemandCast v3.0_clean notebooks in root `notebooks/`."""
    if not NOTEBOOKS_DIR.is_dir():
        return []
    items = []
    for idx, nb in enumerate(sorted(NOTEBOOKS_DIR.glob("*.ipynb")), start=1):
        items.append({
            "index": idx,
            "filename": nb.name,
            "path": f"notebooks/{nb.name}",
            "size_kb": round(nb.stat().st_size / 1024, 1),
        })
    return items


@lru_cache(maxsize=1)
def get_report_figures_catalog() -> dict[str, dict]:
    """Return verified figure URLs served directly from root `reports/` via `/report-figures/`."""
    catalog = {}
    for key, info in REPORT_FIGURES.items():
        rel_path = info["rel_path"]
        exists = (REPORTS_DIR / rel_path).is_file()
        catalog[key] = {
            "key": key,
            "title": info["title"],
            "section": info["section"],
            "rel_path": rel_path,
            "url": f"/report-figures/{rel_path}",
            "available": exists,
        }
    return catalog


@lru_cache(maxsize=1)
def load_v3_source_data():
    """Load Top 50 Canonical SKUs daily sales, enriched catalog metadata, and v3.0_clean metadata."""
    gold = pd.read_parquet(
        _ensure_exists(GOLD_PATH),
        columns=GOLD_COLUMNS,
        filters=[("is_top50_canonical", "==", True)],
    )
    gold["stock_code"] = gold["stock_code"].astype(str)
    gold["date"] = pd.to_datetime(gold["date"]).dt.normalize()
    gold["quantity_raw"] = pd.to_numeric(gold["quantity_raw"], errors="coerce").fillna(0.0).clip(lower=0.0)

    if gold.duplicated(["date", "stock_code"]).any() or not np.isfinite(gold["quantity_raw"]).all():
        raise RuntimeError("Invalid DemandCast v3.0_clean gold_sku_daily data")

    daily = pd.DataFrame({
        "Date": gold["date"],
        "StockCode": gold["stock_code"],
        "DailyQuantity": gold["quantity_raw"].round().astype(int),
        "DataSplit": gold["split"].astype(str),
    }).sort_values(["StockCode", "Date"]).reset_index(drop=True)

    rop_df = load_rop_top50()
    rop_map = load_rop_map()
    if len(rop_df) != 50 or set(rop_df["stock_code"]) != set(daily["StockCode"]):
        raise RuntimeError("Expected exactly the same 50 Top-50 canonical SKUs in gold and ROP tables")

    stability_df = load_top50_stability()
    stability_map = stability_df.set_index("stock_code").to_dict("index")
    stability_counts = {
        tier: int((stability_df["stability_tier"] == tier).sum())
        for tier in ("AX", "AY", "AZ")
    }

    latest_gold = (
        gold.sort_values("date")
        .groupby("stock_code", as_index=False)
        .last()
        .set_index("stock_code")
    )

    products = []
    for rank, row in enumerate(rop_df.to_dict("records"), start=1):
        sku = str(row["stock_code"])
        part = daily[daily["StockCode"] == sku]
        g = latest_gold.loc[sku]
        rop_info = rop_map[sku]
        stab = stability_map.get(sku, {})
        products.append({
            "sku": sku,
            "name": str(row.get("clean_description") or g.get("clean_description") or sku),
            "rank": rank,
            "total_units": int(part["DailyQuantity"].sum()),
            "selling_days": int((part["DailyQuantity"] > 0).sum()),
            "average_daily": float(part["DailyQuantity"].mean()),
            "last_30_units": int(part.tail(30)["DailyQuantity"].sum()),
            # Enriched DemandCast v3.0_clean & NB11/NB13 attributes
            "product_line": str(row.get("product_line") or g.get("product_line") or ""),
            "abc_class": str(g.get("abc_class") or str(row.get("abc_xyz_7d", ""))[:1]),
            "xyz_class": str(g.get("xyz_class") or str(row.get("abc_xyz_7d", ""))[1:2]),
            "abc_xyz_segment": str(row.get("abc_xyz_7d") or g.get("abc_xyz_segment") or ""),
            "stability_tier": str(stab.get("stability_tier") or row.get("abc_xyz_7d") or ""),
            "weekly_cv": round(float(stab["weekly_cv"]), 3) if "weekly_cv" in stab else None,
            "unit_price": round(float(rop_info.get("unit_price_median", g.get("avg_unit_price", 0.0))), 2),
            "safety_stock_ml": int(round(float(rop_info.get("avg_ss_seasonal", rop_info["safety_stock_ml"])))),
            "rop_ml": int(round(float(rop_info.get("latest_cycle4_rop_seasonal", rop_info["latest_cycle4_rop_ml"])))),
            "avg_rop_ml": round(float(rop_info.get("avg_rop_seasonal", rop_info["avg_rop_ml"])), 2),
            "rop_naive_static": round(float(rop_info["rop_naive_static"]), 2),
            "avg_pred_7d": round(float(rop_info["avg_pred_7d_v3_raw"]), 2),
            "target_service_level_pct": float(rop_info.get("seasonal_target_sl_pct", rop_info["target_service_level_pct"])),
            "ml_fill_rate_pct": float(rop_info.get("seasonal_fill_rate_pct", rop_info["ml_fill_rate_pct"])),
            "naive_fill_rate_pct": float(rop_info["naive_fill_rate_pct"]),
            "lost_rev_saved_gbp": round(float(rop_info.get("seasonal_lost_rev_saved_vs_ml_gbp", rop_info["lost_rev_saved_gbp"])), 2),
        })

    gold_meta = load_gold_metadata()
    champion_meta = load_champion_selection()
    ladder = pd.read_csv(_ensure_exists(LADDER_PATH))
    v3_ladder = ladder[ladder["model"] == MODEL_NAME].set_index("tier")
    comp_summary = pd.read_csv(_ensure_exists(COMPARISON_PATH))
    abc_xyz_df = pd.read_csv(_ensure_exists(ABC_XYZ_PATH))
    inv_policy = pd.read_csv(_ensure_exists(INV_POLICY_PATH))
    inv_overall = pd.read_csv(_ensure_exists(INV_OVERALL_PATH))

    all_active = inv_policy[inv_policy["abc_xyz_segment"] == "ALL_ACTIVE"].iloc[0]
    group_a_rows = inv_overall[inv_overall["scope"].str.contains("Group A Core SKUs", na=False)]
    group_a_seasonal = group_a_rows[group_a_rows["policy"] == "Seasonal Asymmetric ML ROP"].iloc[0]
    group_a_base_ml = group_a_rows[group_a_rows["policy"].str.contains("Dynamic ML ROP Base", na=False)].iloc[0]
    group_a_naive = group_a_rows[group_a_rows["policy"] == "Static Naive ROP"].iloc[0]
    all_seasonal_row = inv_overall[
        inv_overall["scope"].str.contains("Active Retail Catalog", na=False)
        & (inv_overall["policy"] == "Seasonal Asymmetric ML ROP")
    ].iloc[0]

    use_seasonal = "seasonal_fill_rate_pct" in inv_policy.columns
    champ_fill_rate = float(all_active["seasonal_fill_rate_pct"]) if use_seasonal else float(all_active["ml_fill_rate_pct"])
    champ_csl = float(all_active["seasonal_csl_pct"]) if use_seasonal else float(all_active["ml_csl_pct"])
    champ_lost_rev = float(all_active["seasonal_lost_revenue_gbp"]) if use_seasonal else float(all_active["ml_lost_revenue_gbp"])
    champ_saved = float(all_active["seasonal_lost_rev_saved_vs_naive_gbp"]) if use_seasonal else float(all_active["lost_revenue_saved_gbp"])
    champ_avg_inv = float(all_active["seasonal_avg_end_inv_gbp"]) if use_seasonal else float(all_active["ml_avg_end_inv_gbp"])
    champ_inv_delta = champ_avg_inv - float(all_active["naive_avg_end_inv_gbp"])
    stockout_reduction_pct = round(champ_saved / float(all_active["naive_lost_revenue_gbp"]) * 100.0, 1)

    group_a_reduction_vs_ml_pct = round(
        (float(group_a_base_ml["stockout_lost_revenue_gbp"]) - float(group_a_seasonal["stockout_lost_revenue_gbp"]))
        / float(group_a_base_ml["stockout_lost_revenue_gbp"])
        * 100.0,
        1,
    )
    group_a_reduction_vs_naive_pct = round(
        (float(group_a_naive["stockout_lost_revenue_gbp"]) - float(group_a_seasonal["stockout_lost_revenue_gbp"]))
        / float(group_a_naive["stockout_lost_revenue_gbp"])
        * 100.0,
        1,
    )

    xgb_raw_store = comp_summary[
        (comp_summary["model"] == "XGB_Tweedie_7D_Raw")
        & (comp_summary["slice"] == "3. Bottom-Up Total Store 7D")
    ]
    xgb_raw_store_acc = float(xgb_raw_store.iloc[0]["accuracy_7d_pct"]) if not xgb_raw_store.empty else 86.4

    class_a_skus = int(abc_xyz_df[abc_xyz_df["abc_class"] == "A"]["n_skus"].sum())

    last_origin = pd.Timestamp(get_v3_demo_origin()) - pd.Timedelta(days=1)
    meta = {
        "project": "DemandCast v3.0_clean · RetailIQ",
        "gold_version": gold_meta.get("gold_version", "v3.0_clean"),
        "silver_version": gold_meta.get("silver_version", "v2.0_flagged"),
        "feature_count": int(gold_meta.get("point_in_time_feature_count", len(forecast_service.FEATURE_COLS))),
        "model_name": champion_meta.get("selected_champion", MODEL_NAME),
        "strategy": "direct_7_day_raw",
        "forecast_horizon_days": 7,
        "selected_sku_count": len(products),
        "active_catalog_sku_count": int(v3_ladder.loc["2. Active Retail Catalog", "n_groups"]),
        "class_a_sku_count": class_a_skus,
        "product_line_count": int(v3_ladder.loc["3. 3-digit Product Line", "n_groups"]),
        "data_last_day": daily["Date"].max().date().isoformat(),
        "test_last_origin": last_origin.date().isoformat(),
        "demo_origin": get_v3_demo_origin(),
        "demo_window_end": (pd.Timestamp(get_v3_demo_origin()) + pd.Timedelta(days=6)).date().isoformat(),
        "valid_origins": list(get_v3_valid_origins()),
        "top50_stability_counts": stability_counts,
        "date_split": {
            "train_end": gold_meta.get("splits", {}).get("train_origin_end", "2011-09-23"),
            "validation_start": gold_meta.get("splits", {}).get("val", ["2011-10-01", "2011-10-28"])[0],
            "validation_end": gold_meta.get("splits", {}).get("val", ["2011-10-01", "2011-10-28"])[1],
            "test_start": gold_meta.get("splits", {}).get("test", ["2011-11-05", "2011-12-02"])[0],
            "test_end": gold_meta.get("splits", {}).get("test", ["2011-11-05", "2011-12-02"])[1],
        },
        "accuracy_ladder": {
            "top50_pct": float(v3_ladder.loc["1. Top 50 Canonical SKUs", "accuracy_7d_pct"]),
            "active_catalog_pct": float(v3_ladder.loc["2. Active Retail Catalog", "accuracy_7d_pct"]),
            "product_line_pct": float(v3_ladder.loc["3. 3-digit Product Line", "accuracy_7d_pct"]),
            "total_store_pct": float(v3_ladder.loc["4. Bottom-Up Total Store 7D", "accuracy_7d_pct"]),
            "xgb_raw_total_store_pct": xgb_raw_store_acc,
        },
        "inventory_impact": {
            "policy_name": "Seasonal Asymmetric ML ROP" if use_seasonal else "Dynamic ML ROP Base",
            "ml_fill_rate_pct": champ_fill_rate,
            "base_ml_fill_rate_pct": float(all_active["ml_fill_rate_pct"]),
            "naive_fill_rate_pct": float(all_active["naive_fill_rate_pct"]),
            "group_a_fill_rate_pct": float(group_a_seasonal["fill_rate_pct"]),
            "group_a_csl_pct": float(group_a_seasonal["csl_achieved_pct"]),
            "group_a_stockout_reduction_vs_ml_pct": group_a_reduction_vs_ml_pct,
            "group_a_stockout_reduction_vs_naive_pct": group_a_reduction_vs_naive_pct,
            "group_a_lost_revenue_gbp": round(float(group_a_seasonal["stockout_lost_revenue_gbp"]), 2),
            "csl_achieved_pct": champ_csl,
            "stockout_damage_reduction_pct": stockout_reduction_pct,
            "lost_revenue_gbp": round(champ_lost_rev, 2),
            "lost_revenue_saved_gbp": round(champ_saved, 2),
            "avg_end_inv_gbp": round(champ_avg_inv, 2),
            "post_peak_end_inv_gbp": round(float(all_seasonal_row["post_peak_ending_inventory_value_gbp"]), 2),
            "inv_capital_delta_gbp": round(champ_inv_delta, 2),
            "mid_cycle_topups": int(all_seasonal_row["mid_cycle_topups_triggered"]),
        },
        "model_artifact": champion_meta.get(
            "best_model_file",
            "reports/v3_clean_benchmark/v3_production/models/v3_direct_7d_best.json",
        ),
        "notebooks_count": len(list_notebooks_v3()),
    }
    return daily, products, meta


@lru_cache(maxsize=1)
def v3_source_hash() -> str:
    digest = hashlib.sha256()
    for path in [
        GOLD_METADATA_PATH,
        PRED_PATH,
        LADDER_PATH,
        COMPARISON_PATH,
        INV_POLICY_PATH,
        INV_OVERALL_PATH,
        ROP_TOP50_PATH,
        MODEL_JSON_PATH,
        ABLATION_V4_PATH,
        CALIBRATION_V4_PATH,
        SKU_FRONTIER_PATH,
        EXOG_ABLATION_PATH,
        Path(__file__),
    ]:
        if path.is_file():
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
    return digest.hexdigest()


def predict_v3_7_days(skus: list[str], origin: str) -> pd.DataFrame:
    """Run live 7-day inference using `v3_direct_7d_best.json` on the 48 Gold features."""
    return forecast_service.predict_v3_live_7d(skus, origin, horizon=7)


def _compute_horizon_metrics() -> list[dict]:
    """Compute H1..H7 daily MAE/RMSE/WAPE on the Top 50 Test set from v3 predictions vs actuals."""
    daily, _, _ = load_v3_source_data()
    preds = load_test_predictions_top50()
    actual_lookup = daily.set_index(["StockCode", "Date"])["DailyQuantity"]

    rows = []
    pooled_cols = [f"pred_v3_pooled_h{h}" for h in range(1, 8)]
    pooled_sums = preds[pooled_cols].clip(lower=0.0).sum(axis=1).to_numpy(dtype=float)
    pred_raw = preds["pred_v3_raw"].clip(lower=0.0).to_numpy(dtype=float)
    scale = np.where(pooled_sums > 0, pred_raw / pooled_sums, 0.0)

    for h in range(1, 8):
        target_dates = preds["date"] + pd.Timedelta(days=h)
        idx = pd.MultiIndex.from_arrays([preds["stock_code"], target_dates])
        y_true = actual_lookup.reindex(idx).fillna(0.0).to_numpy(dtype=float)

        pooled_h = preds[f"pred_v3_pooled_h{h}"].clip(lower=0.0).to_numpy(dtype=float)
        raw_h = np.where(pooled_sums > 0, pooled_h * scale, pred_raw / 7.0)

        for model_label, y_pred in [
            (MODEL_NAME, raw_h),
            ("v3_XGB_Pooled_Daily", pooled_h),
        ]:
            err = np.abs(y_true - y_pred)
            mae = float(np.mean(err))
            rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
            denom = float(np.sum(y_true))
            wape = float(np.sum(err) / denom * 100.0) if denom > 0 else None
            rows.append({
                "Dataset": "test",
                "Model": model_label,
                "Horizon": h,
                "N": int(len(y_true)),
                "MAE": round(mae, 4),
                "RMSE": round(rmse, 4),
                "WAPE_percent": round(wape, 4) if wape is not None else None,
            })
    return rows


@lru_cache(maxsize=1)
def load_v3_metrics() -> dict:
    """Build `/api/model-metrics` payload from root `reports/` (NB04 -> NB13)."""
    ladder_df = pd.read_csv(_ensure_exists(LADDER_PATH))
    comp_summary_df = pd.read_csv(_ensure_exists(COMPARISON_PATH))
    direct_gen_df = pd.read_csv(_ensure_exists(DIRECT_GEN_PATH))
    lr_df = pd.read_csv(_ensure_exists(LR_METRICS_PATH))
    rf_df = pd.read_csv(_ensure_exists(RF_METRICS_PATH))
    xgb_df = pd.read_csv(_ensure_exists(XGB_METRICS_PATH))
    abc_xyz_df = pd.read_csv(_ensure_exists(ABC_XYZ_PATH))
    feat_imp_df = pd.read_csv(_ensure_exists(FEAT_IMP_PATH))
    inv_policy_df = pd.read_csv(_ensure_exists(INV_POLICY_PATH))
    inv_overall_df = pd.read_csv(_ensure_exists(INV_OVERALL_PATH))
    rop_df = load_rop_top50()

    # NB09 -> NB12 scientific verification CSVs
    ablation_v4_df = pd.read_csv(_ensure_exists(ABLATION_V4_PATH))
    calibration_v4_df = pd.read_csv(_ensure_exists(CALIBRATION_V4_PATH))
    sku_frontier_df = pd.read_csv(_ensure_exists(SKU_FRONTIER_PATH))
    top50_stability_df = load_top50_stability()
    exog_ablation_df = pd.read_csv(_ensure_exists(EXOG_ABLATION_PATH))
    exog_drop_one_df = pd.read_csv(_ensure_exists(EXOG_DROP_ONE_PATH))

    all_splits = pd.concat([
        direct_gen_df.assign(slice="Active Retail SKUs"),
        lr_df,
        rf_df,
        xgb_df,
    ], ignore_index=True)

    model_specs = [
        ("v3_Direct_7D_Raw", "v3_Direct_7D_Raw", None, True),
        ("XGB_Tweedie_7D_Raw", "XGB_Tweedie_7D_Raw", "XGB_Tweedie_7D_Raw", False),
        ("XGB_Tweedie_7D_Clean", "XGB_Tweedie_7D_Clean", "XGB_Tweedie_7D_Clean", False),
        ("Random_Forest_7D", "Random_Forest_7D", "Random_Forest_7D", False),
        ("Ridge_Regression_7D", "Ridge_Regression_7D", "Ridge_Regression_7D", False),
        ("Seasonal_Naive_7D", "Seasonal_Naive_7D", "Seasonal_Naive_7D", False),
    ]

    v3_ladder = ladder_df[ladder_df["model"] == MODEL_NAME].set_index("tier")
    comparison = []
    for display_name, split_key, summary_key, chosen in model_specs:
        val_part = all_splits[(all_splits["model"] == split_key) & (all_splits["split"] == "Validation") & (all_splits["slice"] == "Active Retail SKUs")]
        test_part = all_splits[(all_splits["model"] == split_key) & (all_splits["split"] == "Test") & (all_splits["slice"] == "Active Retail SKUs")]
        if val_part.empty or test_part.empty:
            continue
        v = val_part.iloc[0]
        t = test_part.iloc[0]

        if display_name == MODEL_NAME:
            top50_acc = float(v3_ladder.loc["1. Top 50 Canonical SKUs", "accuracy_7d_pct"])
            store_acc = float(v3_ladder.loc["4. Bottom-Up Total Store 7D", "accuracy_7d_pct"])
        else:
            s_top = comp_summary_df[(comp_summary_df["model"] == summary_key) & (comp_summary_df["slice"] == "1. Top 50 Canonical SKUs")]
            s_store = comp_summary_df[(comp_summary_df["model"] == summary_key) & (comp_summary_df["slice"] == "3. Bottom-Up Total Store 7D")]
            top50_acc = float(s_top.iloc[0]["accuracy_7d_pct"]) if not s_top.empty else float(t["accuracy_7d_pct"])
            store_acc = float(s_store.iloc[0]["accuracy_7d_pct"]) if not s_store.empty else float(t["accuracy_7d_pct"])

        comparison.append({
            "Model": display_name,
            "N_Validation": int(v["n_windows"]),
            "MAE_Validation": float(v["mae"]),
            "RMSE_Validation": float(v["rmse"]),
            "WAPE_percent_Validation": float(v["wape_pct"]),
            "Accuracy_Validation": float(v["accuracy_7d_pct"]),
            "N_Test": int(t["n_windows"]),
            "MAE_Test": float(t["mae"]),
            "RMSE_Test": float(t["rmse"]),
            "WAPE_percent_Test": float(t["wape_pct"]),
            "Accuracy_Test": float(t["accuracy_7d_pct"]),
            "Top50_Accuracy_Test": top50_acc,
            "TotalStore_Accuracy_Test": store_acc,
            "RelativeBias_Test": float(t["relative_bias_pct"]),
            "ChosenByValidation": chosen,
        })

    sensitivity = []
    for row in ladder_df.to_dict("records"):
        sensitivity.append({
            "Model": row["model"],
            "Scope": row["tier"],
            "CalendarDays": int(row["n_groups"]),
            "N": int(row["n_windows"]),
            "MAE": float(row["mae"]),
            "RMSE": float(row["rmse"]),
            "WAPE_percent": float(row["wape_pct"]),
            "Accuracy_percent": float(row["accuracy_7d_pct"]),
            "RelativeBias_percent": float(row["relative_bias_pct"]),
        })

    _, _, meta = load_v3_source_data()
    return {
        "comparison": comparison,
        "comparison_summary": _records(comp_summary_df),
        "ladder": _records(ladder_df),
        "horizons": _compute_horizon_metrics(),
        "sensitivity": sensitivity,
        "abc_xyz": _records(abc_xyz_df),
        "feature_importance": _records(feat_imp_df.head(15)),
        "ablation_global_v4": _records(ablation_v4_df),
        "calibration_v4": _records(calibration_v4_df),
        "sku_frontier": _records(sku_frontier_df),
        "top50_stability": _records(top50_stability_df),
        "top50_stability_counts": meta["top50_stability_counts"],
        "exogenous_ablation": _records(exog_ablation_df),
        "exogenous_drop_one": _records(exog_drop_one_df),
        "inventory_policy": _records(inv_policy_df),
        "inventory_overall_comparison": _records(inv_overall_df),
        "inventory_summary": meta["inventory_impact"],
        "rop_top50": _records(rop_df),
        "figures": get_report_figures_catalog(),
        "notebooks": list_notebooks_v3(),
        "metadata": meta,
    }
