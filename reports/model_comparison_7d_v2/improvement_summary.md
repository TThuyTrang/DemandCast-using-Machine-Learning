# DemandCast v2 — Báo cáo Đối chiếu Trước vs. Sau Cải thiện (7-Day Direct Forecasting)

- **Best v2 Model (by 7-Day Cum WAPE):** `hurdle_v2` | **Daily WAPE = 81.38%** (so với XGBoost v1 `88.90%`: **+7.52 điểm %**) | **7-Day Cum WAPE = 51.83%** (so với `54.16%`: **+2.33 điểm %**).
- **Ensemble Weights (Val-optimized):** LGBM=0.00, XGB=0.00, Hurdle=1.00

## 1. Bảng Đối chiếu Overall (Test Set — 193,648 điểm dự báo)
| Model | Daily MAE | Daily RMSE | Daily WAPE (%) | Daily Bias | 7-Day Cum MAE | 7-Day Cum RMSE | 7-Day Cum WAPE (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| hurdle_v2 | 10.78 | 41.10 | **81.38%** | -3.78 | 48.05 | 137.15 | **51.83%** |
| ensemble_v2 | 10.78 | 41.10 | **81.38%** | -3.78 | 48.05 | 137.15 | **51.83%** |
| xgboost_tweedie_v2 | 11.53 | 39.92 | **87.10%** | -0.99 | 48.52 | 123.79 | **52.33%** |
| lgbm_tweedie_v2 | 11.65 | 40.03 | **87.97%** | -0.84 | 49.07 | 124.41 | **52.93%** |
| xgboost_v1_baseline | 11.77 | 40.11 | **88.90%** | -0.78 | 50.21 | 125.17 | **54.16%** |

## 2. Phân tích theo Phân khúc Sản phẩm ABC (Train-Only)
| ABC Class | Model | Daily WAPE (%) | 7-Day Cum WAPE (%) | Daily MAE | Daily Bias |
|---|---|---:|---:|---:|---:|
| A | xgboost_tweedie_v2 | 80.49% | 47.97% | 17.48 | -1.77 |
| A | hurdle_v2 | 74.94% | 48.44% | 16.28 | -6.62 |
| A | ensemble_v2 | 74.94% | 48.44% | 16.28 | -6.62 |
| A | lgbm_tweedie_v2 | 81.37% | 48.54% | 17.67 | -1.52 |
| A | xgboost_v1_baseline | 81.71% | 49.24% | 17.75 | -1.61 |
| B | hurdle_v2 | 91.56% | 57.37% | 7.26 | -2.12 |
| B | ensemble_v2 | 91.56% | 57.37% | 7.26 | -2.12 |
| B | xgboost_tweedie_v2 | 97.87% | 60.96% | 7.76 | -0.55 |
| B | lgbm_tweedie_v2 | 98.74% | 61.67% | 7.83 | -0.48 |
| B | xgboost_v1_baseline | 101.27% | 64.41% | 8.03 | -0.26 |
| C | hurdle_v2 | 102.39% | 62.61% | 6.20 | -1.23 |
| C | ensemble_v2 | 102.39% | 62.61% | 6.20 | -1.23 |
| C | xgboost_tweedie_v2 | 108.12% | 63.82% | 6.54 | -0.28 |
| C | lgbm_tweedie_v2 | 108.91% | 64.36% | 6.59 | -0.19 |
| C | xgboost_v1_baseline | 110.74% | 66.30% | 6.70 | -0.06 |