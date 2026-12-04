# DemandCast v3 — Báo cáo Đối chiếu 3 Cấp Độ (Data-Centric + Pooled Multi-Horizon)

## 1. Cấp độ 1 — Nhu cầu Bán lẻ Cốt lõi (`Retail Core Demand`, đã tách nhiễu sỉ B2B P95 Train-only)
| scope | model_name | daily_wape_pct | daily_acc_pct | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_bias |
| --- | --- | --- | --- | --- | --- | --- |
| Active Retail Catalog (959 SKUs) | LGBM_L1_Retail (Pooled L1) | 71.81 | 28.19 | 54.88 | 45.12 | -71.4479 |
| Active Retail Catalog (959 SKUs) | LGBM_Tweedie_Retail_v3 (Pooled) | 71.23 | 28.77 | 40.78 | 59.22 | -32.2131 |
| Active Retail Catalog (959 SKUs) | XGB_Tweedie_Retail_v3 (Pooled) | 69.93 | 30.07 | 38.92 | 61.08 | -23.1864 |
| Active Retail Catalog (959 SKUs) | Ensemble_Retail_v3 (LGBM+XGB) | 70.28 | 29.72 | 39.5 | 60.5 | -27.6997 |
| Class A Active Retail | LGBM_L1_Retail (Pooled L1) | 68.42 | 31.58 | 51.35 | 48.65 | -127.0277 |
| Class A Active Retail | LGBM_Tweedie_Retail_v3 (Pooled) | 66.49 | 33.51 | 38.51 | 61.49 | -63.3139 |
| Class A Active Retail | XGB_Tweedie_Retail_v3 (Pooled) | 64.98 | 35.02 | 36.4 | 63.6 | -43.9854 |
| Class A Active Retail | Ensemble_Retail_v3 (LGBM+XGB) | 65.39 | 34.61 | 37.05 | 62.95 | -53.6496 |
| Top 50 Active Retail SKUs | LGBM_L1_Retail (Pooled L1) | 68.71 | 31.29 | 53.84 | 46.16 | -378.6303 |
| Top 50 Active Retail SKUs | LGBM_Tweedie_Retail_v3 (Pooled) | 64.32 | 35.68 | 39.29 | 60.71 | -217.4626 |
| Top 50 Active Retail SKUs | XGB_Tweedie_Retail_v3 (Pooled) | 61.58 | 38.42 | 35.97 | 64.03 | -156.614 |
| Top 50 Active Retail SKUs | Ensemble_Retail_v3 (LGBM+XGB) | 62.45 | 37.55 | 37.02 | 62.98 | -187.0383 |

## 2. Cấp độ 2 — Dự báo 7 ngày theo Phân cấp Dòng sản phẩm (`Product Hierarchy`)
| hierarchy_level | n_groups | model_type | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_bias |
| --- | --- | --- | --- | --- | --- |
| SKU Direct 7D (959 Active) | 959 | Product_Family_7D_Model (Direct 7D Tweedie) | 38.49 | 61.51 | -14.05 |
| 5-digit Product Family | 919 | Product_Family_7D_Model (Direct 7D Tweedie) | 37.98 | 62.02 | -13.68 |
| 3-digit Product Line | 66 | Product_Family_7D_Model (Direct 7D Tweedie) | 22.53 | 77.47 | -341.72 |
| 2-digit Department | 23 | Product_Family_7D_Model (Direct 7D Tweedie) | 29.29 | 70.71 | -1648.1 |
| 5-digit Product Family (Bottom-Up SKU v3) | 919 | Pooled_SKU_Ensemble_v3 (Bottom-Up) | 39.1 | 60.9 | -28.91 |
| 3-digit Product Line (Bottom-Up SKU v3) | 66 | Pooled_SKU_Ensemble_v3 (Bottom-Up) | 23.61 | 76.39 | -402.49 |
| 2-digit Department (Bottom-Up SKU v3) | 23 | Pooled_SKU_Ensemble_v3 (Bottom-Up) | 20.76 | 79.24 | -1154.96 |
| Total Store Retail 7D (Bottom-Up SKU v3) | 1 | Pooled_SKU_Ensemble_v3 (Bottom-Up) | 19.6 | 80.4 | -26564.05 |

## 3. Cấp độ 3 — Đối chiếu 1-1 trên `Gross Demand` thô (`988` SKUs: v1 vs v2 vs v3)
| model_name | daily_mae | daily_rmse | daily_wape_pct | daily_bias | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_rmse |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Two-Stage Hurdle v2 | 10.7778 | 41.101 | 81.38 | -3.7811 | 51.83 | 48.17 | 137.1476 |
| Hybrid_ABC_Router (v2) | 11.3705 | 39.9848 | 85.86 | -1.4948 | 52.02 | 47.98 | 124.6801 |
| XGB_Tweedie_Gross_v3 (Pooled + Cust/Fam/YoY) | 11.482 | 39.8404 | 86.7 | -1.1872 | 52.09 | 47.91 | 120.9657 |
| XGBoost Tweedie v2 | 11.5348 | 39.9173 | 87.1 | -0.9908 | 52.33 | 47.67 | 123.7928 |
| LightGBM Tweedie v2 | 11.6502 | 40.027 | 87.97 | -0.8399 | 52.93 | 47.07 | 124.4145 |
| XGBoost v1 (Baseline cũ) | 11.7731 | 40.1144 | 88.9 | -0.7766 | 54.16 | 45.84 | 125.1745 |
| Baseline (Seasonal Naive) | 14.7942 | 52.8081 | 111.71 | -0.0727 | 64.07 | 35.93 | 140.3829 |
