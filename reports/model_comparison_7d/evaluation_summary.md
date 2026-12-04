# DemandCast — 7-Day Direct Multi-Horizon Model Evaluation Summary

- **Generated (UTC):** `2026-12-04T09:37:49+00:00`
- **Strategy:** Direct Multi-Horizon Forecasting ($H = 1 \dots 7$, 7 independent models per algorithm, negative predictions clipped to 0)
- **Evaluation Window (Test):** `2011-11-05` → `2011-12-02` (28 forecast origins × 988 SKUs × 7 horizons = **193,648 forecast points**)
- **Data Leakage Controls:** 7-day embargo gap between Train/Val and Val/Test; Train-only SKU eligibility; `.shift(1)` before all rolling windows; Train-only imputation/scaling.
- **Zero-Actual SKU Handling:** 59 SKUs had `sum_actual == 0` on Test; their `wape_pct` is stored as `Null` (`has_positive_actual = False`) to prevent division by zero.
- **Reference Moving Average 7d WAPE:** `105.17%` (vs primary Seasonal Naive Baseline `111.71%`).

## 1. Overall Performance Comparison (Test Set)

| Model | Daily MAE | Daily RMSE | Daily WAPE (%) | Daily Bias | 7-Day Cum MAE | 7-Day Cum WAPE (%) | Avg Rank |
|---|---:|---:|---:|---:|---:|---:|---:|
| **XGBoost (Tweedie)** | 11.77 | 40.11 | **88.90%** | -0.78 | 50.21 | **54.16%** | 1.60 |
| **Random Forest** | 11.85 | 39.94 | **89.50%** | -0.68 | 51.40 | **55.45%** | 1.80 |
| **Linear Regression (Ridge)** | 13.54 | 40.83 | **102.24%** | +0.92 | 57.22 | **61.72%** | 3.20 |
| **Baseline (Seasonal Naive)** | 14.79 | 52.81 | **111.71%** | -0.07 | 59.40 | **64.07%** | 3.40 |

## 2. WAPE (%) Breakdown by Forecast Horizon ($H_1 \rightarrow H_7$)

| Model | H1 (%) | H2 (%) | H3 (%) | H4 (%) | H5 (%) | H6 (%) | H7 (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline (Seasonal Naive) | 112.04% | 112.37% | 111.73% | 111.99% | 111.69% | 110.24% | 111.92% |
| Linear Regression (Ridge) | 102.95% | 104.81% | 102.88% | 101.19% | 101.09% | 101.04% | 101.81% |
| Random Forest | 88.71% | 90.33% | 89.17% | 89.20% | 89.28% | 88.97% | 90.87% |
| XGBoost (Tweedie) | 88.55% | 90.14% | 88.08% | 89.15% | 88.89% | 88.46% | 89.03% |

## 3. Key Findings & Best Model

- **Best Overall Model:** **XGBoost (Tweedie)** (Daily WAPE = **88.90%**, 7-Day Cumulative WAPE = **54.16%**, MAE = **11.77**, RMSE = **40.11**, Bias = **-0.78**).
- **Improvement vs Seasonal Naive Baseline:** Giảm **+22.81 điểm %** ở Daily WAPE và giảm **+9.91 điểm %** ở 7-Day Cumulative WAPE.
- **Hyperparameters Selected on Validation:**
  - *Linear Regression (Ridge):* `alpha` tuned per horizon from `[1.0, 10.0, 100.0, 1000.0, 5000.0, 20000.0]`.
  - *Random Forest:* `n_estimators=100`, `max_depth=12`, `min_samples_leaf=20`, `max_features='sqrt'`, `max_samples=0.3`.
  - *XGBoost:* `objective='reg:tweedie'`, `tweedie_variance_power=1.7`, `learning_rate=0.05`, `max_depth=6`, `early_stopping_rounds=30`.
- **Limitations & Next Steps:**
  - Tập Test nằm đúng cao điểm mua sắm Q4 UK (tháng 11–đầu tháng 12), nên các đơn B2B mua sỉ đột biến vẫn gây sai số RMSE cục bộ ở nhóm SKU biến động mạnh.
  - Bước cải tiến tiếp theo: bổ sung lịch ngày nghỉ/đóng cửa chính thức (UK Bank Holidays), tách riêng mô hình cho nhóm B2B vs Retail hoặc thử nghiệm LightGBM/CatBoost với mã hóa SKU categorical & quantile/prediction intervals.
