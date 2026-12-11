"""DemandCast v3.0_clean direct 7-day forecast service (Read-Only root artifacts).

Loads the champion XGBoost Tweedie Direct 7D model from:
    reports/v3_clean_benchmark/v3_production/models/v3_direct_7d_best.json
and runs point-in-time inference on the exact 48 Gold features in:
    data/3_gold/gold_sku_daily.parquet

All root files under `data/`, `configs/`, and `reports/` are accessed strictly
read-only so SHA-256 digests in `data/3_gold/gold_metadata.json` never change.
"""
from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

WEB_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = WEB_ROOT.parent
GOLD_DIR = PROJECT_ROOT / "data" / "3_gold"
SILVER_DIR = PROJECT_ROOT / "data" / "2_silver"
CONFIGS_DIR = PROJECT_ROOT / "configs"
REPORTS_DIR = PROJECT_ROOT / "reports"

GOLD_SKU_PATH = GOLD_DIR / "gold_sku_daily.parquet"
GOLD_METADATA_PATH = GOLD_DIR / "gold_metadata.json"
V3_PROD_DIR = REPORTS_DIR / "v3_clean_benchmark" / "v3_production"
CHAMPION_MODEL_PATH = V3_PROD_DIR / "models" / "v3_direct_7d_best.json"
CHAMPION_META_PATH = V3_PROD_DIR / "v3_champion_selection.json"
PRED_PARQUET_PATH = V3_PROD_DIR / "v3_production_test_predictions.parquet"

# Exact 48 point-in-time feature columns matching NB08 & v3_direct_7d_best.json
FEATURE_COLS: list[str] = [
    "quantity_raw", "qty_retail_capped", "invoice_count", "unique_customers",
    "guest_qty_share", "avg_unit_price", "b2b_flagged_qty", "return_qty",
    "ret_lag_1", "ret_lag_2", "ret_lag_6", "ret_lag_7", "ret_lag_13", "ret_lag_14", "ret_lag_27", "ret_lag_28",
    "raw_lag_1", "raw_lag_2", "raw_lag_6", "raw_lag_7", "raw_lag_13", "raw_lag_14", "raw_lag_27", "raw_lag_28",
    "roll_mean_7", "roll_std_7", "roll_max_7", "roll_mean_14", "roll_mean_28", "roll_std_28",
    "same_dow_4w_mean", "ewma_7", "ewma_14", "ewma_28", "momentum_7_28",
    "days_since_last_sale", "zero_ratio_28d", "sku_age_days",
    "price_rel_to_28d", "repeat_customer_share_28d", "return_rate_28d",
    "line_roll_mean_7", "family_roll_mean_7", "YoY_lag_364",
    "day_of_week", "week_of_year", "month", "days_to_christmas",
]
FEATURE_COLUMNS = FEATURE_COLS


@lru_cache(maxsize=1)
def load_v3_model_bundle(model_path: str | Path | None = None) -> tuple[xgb.XGBRegressor, dict]:
    """Load the champion XGBoost Direct 7D model and its selection metadata (read-only)."""
    target_model = Path(model_path) if model_path is not None else CHAMPION_MODEL_PATH
    if not target_model.is_file():
        raise FileNotFoundError(f"Thiếu mô hình vô địch DemandCast v3: {target_model}")
    if not CHAMPION_META_PATH.is_file():
        raise FileNotFoundError(f"Thiếu metadata mô hình DemandCast v3: {CHAMPION_META_PATH}")

    model = xgb.XGBRegressor()
    model.load_model(str(target_model))
    with CHAMPION_META_PATH.open("r", encoding="utf-8") as stream:
        selection_meta = json.load(stream)

    metadata = {
        "model_name": selection_meta.get("selected_champion", "v3_Direct_7D_Raw"),
        "strategy": "direct_7_day_raw",
        "forecast_horizon_days": 7,
        "feature_count": len(FEATURE_COLS),
        "features": list(FEATURE_COLS),
        "model_file": target_model.relative_to(PROJECT_ROOT).as_posix()
        if target_model.is_relative_to(PROJECT_ROOT)
        else str(target_model),
        "selection": selection_meta,
    }
    return model, metadata


@lru_cache(maxsize=1)
def _load_top50_gold_features() -> pd.DataFrame:
    """Read only Top 50 Canonical SKUs and the 48 model features from gold_sku_daily.parquet."""
    if not GOLD_SKU_PATH.is_file():
        raise FileNotFoundError(f"Thiếu Gold dataset: {GOLD_SKU_PATH}")
    cols = ["stock_code", "date", "target_raw", "split"] + FEATURE_COLS
    df = pd.read_parquet(
        GOLD_SKU_PATH,
        columns=cols,
        filters=[("is_top50_canonical", "==", True)],
    )
    df["stock_code"] = df["stock_code"].astype(str)
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    return df.sort_values(["stock_code", "date"]).reset_index(drop=True)


@lru_cache(maxsize=1)
def _load_top50_pooled_profiles() -> pd.DataFrame:
    """Read Top 50 daily shape profiles (`pred_v3_pooled_h1..h7`) from test predictions parquet."""
    if not PRED_PARQUET_PATH.is_file():
        raise FileNotFoundError(f"Thiếu tệp dự báo kiểm định v3: {PRED_PARQUET_PATH}")
    cols = ["stock_code", "date", "target_raw", "pred_v3_raw", "pred_v3_best"] + [
        f"pred_v3_pooled_h{h}" for h in range(1, 8)
    ]
    df = pd.read_parquet(
        PRED_PARQUET_PATH,
        columns=cols,
        filters=[("is_top50_canonical", "==", True)],
    )
    df["stock_code"] = df["stock_code"].astype(str)
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    return df.sort_values(["stock_code", "date"]).reset_index(drop=True)


def get_valid_origins() -> tuple[str, ...]:
    """Return all 28 valid test forecast start dates (t+1) in YYYY-MM-DD format."""
    profiles = _load_top50_pooled_profiles()
    dates = sorted((profiles["date"].drop_duplicates() + pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d").tolist())
    return tuple(dates)


def predict_v3_live_7d(skus: list[str], origin: str, horizon: int = 7) -> pd.DataFrame:
    """Run live 7-day forecast using `v3_direct_7d_best.json` on the 48 Gold features.

    `origin` is the first forecast day (t+1); point-in-time features are read strictly
    at `date == origin - 1 day` (t), never inspecting observations inside [t+1, t+7].
    Daily H1..H7 quantities preserve the exact 7-day sum predicted by `v3_direct_7d_best.json`
    while following the closed-day / weekday profile from `pred_v3_pooled_h1..h7`.
    """
    if horizon != 7:
        raise ValueError("DemandCast v3 hỗ trợ đúng chân trời 7 ngày.")
    skus = [str(s) for s in skus]
    if not skus:
        raise ValueError("Phải có ít nhất một mã SKU.")
    if len(skus) != len(set(skus)):
        raise ValueError("Danh sách SKU không được trùng lặp.")

    origin_ts = pd.Timestamp(origin).normalize()
    origin_date = origin_ts - pd.Timedelta(days=1)

    gold = _load_top50_gold_features()
    feature_slice = gold[(gold["date"] == origin_date) & (gold["stock_code"].isin(skus))]
    if feature_slice["stock_code"].nunique() != len(skus):
        missing = sorted(set(skus) - set(feature_slice["stock_code"]))
        raise ValueError(f"Không có bộ 48 đặc trưng Gold tại origin {origin_date.date()} cho SKU: {missing}")

    feature_slice = feature_slice.set_index("stock_code").loc[skus]
    x_matrix = feature_slice[FEATURE_COLS].to_numpy(dtype=np.float32)

    model, meta = load_v3_model_bundle()
    raw_preds = np.asarray(model.predict(x_matrix), dtype=float)
    if len(raw_preds) != len(skus) or not np.isfinite(raw_preds).all():
        raise RuntimeError("Mô hình v3_Direct_7D_Raw trả về giá trị dự báo không hợp lệ.")
    raw_preds = np.maximum(raw_preds, 0.0)

    profiles = _load_top50_pooled_profiles()
    profile_slice = profiles[(profiles["date"] == origin_date) & (profiles["stock_code"].isin(skus))].set_index("stock_code")
    pooled_cols = [f"pred_v3_pooled_h{h}" for h in range(1, 8)]

    rows = []
    for sku, total_pred in zip(skus, raw_preds):
        gold_row = feature_slice.loc[sku]
        target_7d = float(gold_row["target_raw"]) if pd.notna(gold_row["target_raw"]) else None
        if sku in profile_slice.index:
            prof = profile_slice.loc[sku]
            if target_7d is None and pd.notna(prof["target_raw"]):
                target_7d = float(prof["target_raw"])
            pooled_vec = np.array([max(0.0, float(prof[c])) for c in pooled_cols], dtype=float)
        else:
            pooled_vec = np.ones(7, dtype=float)

        pooled_sum = float(pooled_vec.sum())
        if pooled_sum > 0:
            daily_preds = pooled_vec * (float(total_pred) / pooled_sum)
        else:
            daily_preds = np.full(7, float(total_pred) / 7.0, dtype=float)

        for h in range(1, 8):
            rows.append({
                "Date": origin_ts + pd.Timedelta(days=h - 1),
                "StockCode": sku,
                "Horizon": h,
                "PredictedQuantity": float(daily_preds[h - 1]),
                "TargetRaw7D": max(0.0, target_7d) if target_7d is not None else None,
                "PredV3Raw7D": float(total_pred),
                "InferenceModel": meta["model_name"],
                "ModelArtifact": meta["model_file"],
            })

    output = pd.DataFrame(rows)
    assert len(output) == len(skus) * horizon
    return output


def load_model_bundle(models_dir=None):
    """Compatibility alias returning `(model, metadata)` from root v3 champion model."""
    if models_dir is not None:
        candidate = Path(models_dir) / "v3_direct_7d_best.json"
        if candidate.is_file():
            return load_v3_model_bundle(candidate)
    return load_v3_model_bundle()


def predict_from_saved_model(history_data=None, origin="2011-12-03", skus=None, models_dir=None):
    """Compatibility entry point delegating to live DemandCast v3.0_clean 48-feature inference."""
    if not skus:
        raise ValueError("Phải truyền danh sách SKU hợp lệ.")
    return predict_v3_live_7d(list(skus), origin)
