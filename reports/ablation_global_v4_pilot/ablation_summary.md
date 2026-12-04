# Báo cáo Ablation Pilot v4: Global LightGBM vs. Global CatBoost

- **Tỷ trọng 5 biến Categorical (`sku`, `product_family`, `product_line`, `department`, `abc_xyz_segment`):** LightGBM = `12.66%` | CatBoost = `7.10%`.

## Bảng Đối chiếu Đầy đủ Trên 4 Lát Cắt Chuẩn
| slice | model_name | daily_wape_pct | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_rmse | cum_7d_bias |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Top 50 Active Retail SKUs | v3_Direct_7D_Benchmark | None | 34.31 | 65.69 | None | None |
| 1. Top 50 Active Retail SKUs | v3_XGB_Tweedie_Retail (No Cat) | 61.58 | 35.97 | 64.03 | 404.36 | -156.61 |
| 1. Top 50 Active Retail SKUs | Global_CatBoost_Tweedie (Refit) | 63.31 | 37.88 | 62.12 | 422.06 | -182.8 |
| 1. Top 50 Active Retail SKUs | Global_CatBoost_Tweedie (Val-Stop) | 63.79 | 38.66 | 61.34 | 433.23 | -201.42 |
| 1. Top 50 Active Retail SKUs | Blend_50_50 (Refit) | 64.02 | 38.79 | 61.21 | 430.56 | -208.01 |
| 1. Top 50 Active Retail SKUs | v3_LGBM_Tweedie_Retail (No Cat) | 64.32 | 39.29 | 60.71 | 438.28 | -217.46 |
| 1. Top 50 Active Retail SKUs | Blend_50_50 (Val-Stop) | 64.89 | 40.13 | 59.87 | 447.04 | -226.5 |
| 1. Top 50 Active Retail SKUs | Global_LightGBM_Tweedie (Refit) | 65.35 | 40.3 | 59.7 | 444.74 | -233.21 |
| 1. Top 50 Active Retail SKUs | Global_LightGBM_Tweedie (Val-Stop) | 66.36 | 42.03 | 57.97 | 464.85 | -251.58 |
| 2. Class A Active Retail (406 SKUs) | v3_XGB_Tweedie_Retail (No Cat) | 64.98 | 36.4 | 63.6 | 180.46 | -43.99 |
| 2. Class A Active Retail (406 SKUs) | Blend_50_50 (Refit) | 66.42 | 38.15 | 61.85 | 189.76 | -60.38 |
| 2. Class A Active Retail (406 SKUs) | Global_CatBoost_Tweedie (Refit) | 66.32 | 38.3 | 61.7 | 186.89 | -54.57 |
| 2. Class A Active Retail (406 SKUs) | v3_LGBM_Tweedie_Retail (No Cat) | 66.49 | 38.51 | 61.49 | 193.66 | -63.31 |
| 2. Class A Active Retail (406 SKUs) | Global_LightGBM_Tweedie (Refit) | 67.14 | 38.83 | 61.17 | 196.32 | -66.19 |
| 2. Class A Active Retail (406 SKUs) | Global_CatBoost_Tweedie (Val-Stop) | 67.11 | 38.85 | 61.15 | 192.95 | -58.88 |
| 2. Class A Active Retail (406 SKUs) | Blend_50_50 (Val-Stop) | 67.43 | 39.11 | 60.89 | 197.08 | -65.58 |
| 2. Class A Active Retail (406 SKUs) | Global_LightGBM_Tweedie (Val-Stop) | 68.16 | 40.0 | 60.0 | 203.91 | -72.28 |
| 3. Active Retail Catalog (959 SKUs) | v3_Direct_7D_Benchmark | None | 38.49 | 61.51 | 117.92 | -14.05 |
| 3. Active Retail Catalog (959 SKUs) | v3_XGB_Tweedie_Retail (No Cat) | 69.93 | 38.92 | 61.08 | 121.27 | -23.19 |
| 3. Active Retail Catalog (959 SKUs) | Blend_50_50 (Refit) | 71.23 | 40.57 | 59.43 | 127.33 | -30.94 |
| 3. Active Retail Catalog (959 SKUs) | v3_LGBM_Tweedie_Retail (No Cat) | 71.23 | 40.78 | 59.22 | 129.69 | -32.21 |
| 3. Active Retail Catalog (959 SKUs) | Global_CatBoost_Tweedie (Refit) | 71.24 | 40.82 | 59.18 | 125.55 | -28.29 |
| 3. Active Retail Catalog (959 SKUs) | Global_LightGBM_Tweedie (Refit) | 71.79 | 41.11 | 58.89 | 131.51 | -33.6 |
| 3. Active Retail Catalog (959 SKUs) | Global_CatBoost_Tweedie (Val-Stop) | 71.97 | 41.23 | 58.77 | 129.25 | -30.14 |
| 3. Active Retail Catalog (959 SKUs) | Blend_50_50 (Val-Stop) | 72.14 | 41.36 | 58.64 | 131.87 | -33.34 |
| 3. Active Retail Catalog (959 SKUs) | Global_LightGBM_Tweedie (Val-Stop) | 72.7 | 42.11 | 57.89 | 136.27 | -36.53 |
| 4a. Bottom-Up Product Line (66) | v3_XGB_Tweedie_Retail (No Cat) | None | 22.22 | 77.78 | 862.21 | -336.9 |
| 4a. Bottom-Up Product Line (66) | v3_Direct_7D_Benchmark | None | 22.53 | 77.47 | 855.82 | -341.72 |
| 4a. Bottom-Up Product Line (66) | Global_CatBoost_Tweedie (Refit) | None | 24.32 | 75.68 | 939.98 | -411.07 |
| 4a. Bottom-Up Product Line (66) | Global_CatBoost_Tweedie (Val-Stop) | None | 24.86 | 75.14 | 917.39 | -437.96 |
| 4a. Bottom-Up Product Line (66) | Blend_50_50 (Refit) | None | 25.15 | 74.85 | 950.45 | -449.64 |
| 4a. Bottom-Up Product Line (66) | v3_LGBM_Tweedie_Retail (No Cat) | None | 25.78 | 74.22 | 954.72 | -468.07 |
| 4a. Bottom-Up Product Line (66) | Blend_50_50 (Val-Stop) | None | 26.31 | 73.69 | 967.31 | -484.4 |
| 4a. Bottom-Up Product Line (66) | Global_LightGBM_Tweedie (Refit) | None | 26.48 | 73.52 | 977.03 | -488.21 |
| 4a. Bottom-Up Product Line (66) | Global_LightGBM_Tweedie (Val-Stop) | None | 28.1 | 71.9 | 1028.06 | -530.84 |
| 4b. Bottom-Up Total Store (7D) | v3_Direct_7D_Benchmark | None | 13.87 | 86.13 | None | -12569.4 |
| 4b. Bottom-Up Total Store (7D) | v3_XGB_Tweedie_Retail (No Cat) | None | 16.84 | 83.16 | 32100.66 | -22235.73 |
| 4b. Bottom-Up Total Store (7D) | Global_CatBoost_Tweedie (Refit) | None | 19.98 | 80.02 | 35848.79 | -27130.85 |
| 4b. Bottom-Up Total Store (7D) | Global_CatBoost_Tweedie (Val-Stop) | None | 21.28 | 78.72 | 34625.31 | -28905.11 |
| 4b. Bottom-Up Total Store (7D) | Blend_50_50 (Refit) | None | 21.8 | 78.2 | 36435.98 | -29676.23 |
| 4b. Bottom-Up Total Store (7D) | v3_LGBM_Tweedie_Retail (No Cat) | None | 22.7 | 77.3 | 36684.21 | -30892.36 |
| 4b. Bottom-Up Total Store (7D) | Blend_50_50 (Val-Stop) | None | 23.49 | 76.51 | 37058.5 | -31970.23 |
| 4b. Bottom-Up Total Store (7D) | Global_LightGBM_Tweedie (Refit) | None | 23.68 | 76.32 | 37571.27 | -32221.61 |
| 4b. Bottom-Up Total Store (7D) | Global_LightGBM_Tweedie (Val-Stop) | None | 25.74 | 74.26 | 39866.79 | -35035.34 |
