# Báo cáo Ablation Pilot v4 (Schema chuẩn `v3.0_clean`): Global LightGBM vs. Global CatBoost

- **Dữ liệu đầu vào (Read-Only):** `data/2_silver/silver_sales.parquet` (991,989 dòng) & `data/3_gold/gold_sku_daily.parquet` (`3,837` Active Retail SKUs, `48` đặc trưng số chuẩn `FEATURE_COLS` + `5` biến Categorical Global).
- **Tỷ trọng 5 biến Categorical (`sku_id`, `product_family_id`, `product_line_id`, `department_id`, `abc_xyz_id`):** LightGBM = `11.73%` | CatBoost = `8.07%`.

## Bảng Đối chiếu Đầy đủ Trên 5 Lát Cắt Chuẩn (Test 28 Ngày: `2011-11-05` → `2011-12-02`)
| slice | model_name | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_mae | cum_7d_rmse | cum_7d_bias | cum_7d_rel_bias_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Top 50 Canonical SKUs | Global_CatBoost_Tweedie (Refit) | 41.33 | 58.67 | 186.68 | 286.38 | -65.55 | -14.51 |
| 1. Top 50 Canonical SKUs | Global_CatBoost_Tweedie (Val-Stop) | 42.19 | 57.81 | 190.56 | 284.54 | -14.47 | -3.2 |
| 1. Top 50 Canonical SKUs | v3_Direct_7D_Raw (No Cat) | 43.57 | 56.43 | 196.79 | 314.67 | -83.37 | -18.46 |
| 1. Top 50 Canonical SKUs | Blend_50_50 (Refit) | 43.58 | 56.42 | 196.8 | 313.23 | -88.99 | -19.7 |
| 1. Top 50 Canonical SKUs | Blend_50_50 (Val-Stop) | 43.86 | 56.14 | 198.07 | 313.14 | -67.08 | -14.85 |
| 1. Top 50 Canonical SKUs | v3_Direct_7D_Capped_P95 (No Cat) | 44.73 | 55.27 | 202.01 | 331.29 | -124.57 | -27.58 |
| 1. Top 50 Canonical SKUs | v3_XGB_Pooled_Daily (No Cat) | 46.9 | 53.1 | 211.83 | 353.32 | -123.63 | -27.37 |
| 1. Top 50 Canonical SKUs | Global_LightGBM_Tweedie (Refit) | 47.3 | 52.7 | 213.62 | 349.18 | -112.43 | -24.89 |
| 1. Top 50 Canonical SKUs | Global_LightGBM_Tweedie (Val-Stop) | 48.49 | 51.51 | 219.01 | 361.77 | -119.68 | -26.5 |
| 2. Class A Active Retail (984 SKUs) | Global_CatBoost_Tweedie (Refit) | 49.5 | 50.5 | 50.08 | 125.77 | -11.59 | -11.46 |
| 2. Class A Active Retail (984 SKUs) | v3_Direct_7D_Raw (No Cat) | 49.61 | 50.39 | 50.19 | 132.34 | -15.47 | -15.29 |
| 2. Class A Active Retail (984 SKUs) | v3_Direct_7D_Capped_P95 (No Cat) | 49.65 | 50.35 | 50.23 | 137.94 | -27.63 | -27.31 |
| 2. Class A Active Retail (984 SKUs) | Blend_50_50 (Refit) | 49.95 | 50.05 | 50.53 | 134.35 | -16.18 | -15.99 |
| 2. Class A Active Retail (984 SKUs) | v3_XGB_Pooled_Daily (No Cat) | 51.07 | 48.93 | 51.67 | 142.15 | -21.2 | -20.96 |
| 2. Class A Active Retail (984 SKUs) | Blend_50_50 (Val-Stop) | 51.48 | 48.52 | 52.08 | 134.84 | -9.54 | -9.43 |
| 2. Class A Active Retail (984 SKUs) | Global_LightGBM_Tweedie (Refit) | 51.59 | 48.41 | 52.19 | 145.72 | -20.76 | -20.52 |
| 2. Class A Active Retail (984 SKUs) | Global_LightGBM_Tweedie (Val-Stop) | 52.53 | 47.47 | 53.14 | 148.87 | -20.39 | -20.15 |
| 2. Class A Active Retail (984 SKUs) | Global_CatBoost_Tweedie (Val-Stop) | 52.92 | 47.08 | 53.54 | 126.3 | 1.3 | 1.29 |
| 3. Active Retail Catalog (3,837 SKUs) | v3_Direct_7D_Capped_P95 (No Cat) | 54.47 | 45.53 | 21.46 | 78.26 | -9.99 | -25.36 |
| 3. Active Retail Catalog (3,837 SKUs) | Global_CatBoost_Tweedie (Refit) | 55.07 | 44.93 | 21.69 | 72.11 | -4.16 | -10.56 |
| 3. Active Retail Catalog (3,837 SKUs) | Blend_50_50 (Refit) | 55.1 | 44.9 | 21.71 | 76.19 | -5.74 | -14.56 |
| 3. Active Retail Catalog (3,837 SKUs) | v3_Direct_7D_Raw (No Cat) | 55.22 | 44.78 | 21.76 | 75.18 | -4.83 | -12.25 |
| 3. Active Retail Catalog (3,837 SKUs) | Global_LightGBM_Tweedie (Refit) | 56.28 | 43.72 | 22.17 | 81.79 | -7.31 | -18.56 |
| 3. Active Retail Catalog (3,837 SKUs) | Blend_50_50 (Val-Stop) | 56.31 | 43.69 | 22.18 | 77.07 | -4.2 | -10.66 |
| 3. Active Retail Catalog (3,837 SKUs) | v3_XGB_Pooled_Daily (No Cat) | 56.59 | 43.41 | 22.29 | 80.07 | -6.39 | -16.21 |
| 3. Active Retail Catalog (3,837 SKUs) | Global_LightGBM_Tweedie (Val-Stop) | 57.03 | 42.97 | 22.47 | 84.1 | -7.85 | -19.92 |
| 3. Active Retail Catalog (3,837 SKUs) | Global_CatBoost_Tweedie (Val-Stop) | 57.63 | 42.37 | 22.7 | 72.76 | -0.55 | -1.41 |
| 4a. Bottom-Up Product Line (114 lines) | Global_CatBoost_Tweedie (Refit) | 21.25 | 78.75 | 281.83 | 626.21 | -139.99 | -10.56 |
| 4a. Bottom-Up Product Line (114 lines) | Global_CatBoost_Tweedie (Val-Stop) | 21.55 | 78.45 | 285.74 | 619.02 | -18.68 | -1.41 |
| 4a. Bottom-Up Product Line (114 lines) | Blend_50_50 (Val-Stop) | 22.63 | 77.37 | 300.04 | 682.98 | -141.39 | -10.66 |
| 4a. Bottom-Up Product Line (114 lines) | v3_Direct_7D_Raw (No Cat) | 22.9 | 77.1 | 303.61 | 693.2 | -162.42 | -12.25 |
| 4a. Bottom-Up Product Line (114 lines) | Blend_50_50 (Refit) | 22.99 | 77.01 | 304.86 | 693.44 | -193.06 | -14.56 |
| 4a. Bottom-Up Product Line (114 lines) | v3_XGB_Pooled_Daily (No Cat) | 25.39 | 74.61 | 336.64 | 785.01 | -214.94 | -16.21 |
| 4a. Bottom-Up Product Line (114 lines) | Global_LightGBM_Tweedie (Refit) | 25.71 | 74.29 | 340.9 | 788.76 | -246.13 | -18.56 |
| 4a. Bottom-Up Product Line (114 lines) | Global_LightGBM_Tweedie (Val-Stop) | 26.71 | 73.29 | 354.11 | 826.74 | -264.1 | -19.92 |
| 4a. Bottom-Up Product Line (114 lines) | v3_Direct_7D_Capped_P95 (No Cat) | 28.89 | 71.11 | 383.08 | 896.97 | -336.22 | -25.36 |
| 4b. Bottom-Up Total Store (7D) | Global_CatBoost_Tweedie (Val-Stop) | 9.57 | 90.43 | 14469.12 | 17518.57 | -2129.5 | -1.41 |
| 4b. Bottom-Up Total Store (7D) | Global_CatBoost_Tweedie (Refit) | 12.44 | 87.56 | 18807.69 | 22904.57 | -15959.4 | -10.56 |
| 4b. Bottom-Up Total Store (7D) | Blend_50_50 (Val-Stop) | 12.65 | 87.35 | 19125.56 | 23693.04 | -16118.38 | -10.66 |
| 4b. Bottom-Up Total Store (7D) | v3_Direct_7D_Raw (No Cat) | 14.09 | 85.91 | 21296.43 | 26701.18 | -18515.65 | -12.25 |
| 4b. Bottom-Up Total Store (7D) | Blend_50_50 (Refit) | 15.45 | 84.55 | 23361.1 | 27977.57 | -22009.15 | -14.56 |
| 4b. Bottom-Up Total Store (7D) | v3_XGB_Pooled_Daily (No Cat) | 17.46 | 82.54 | 26398.57 | 32432.08 | -24503.65 | -16.21 |
| 4b. Bottom-Up Total Store (7D) | Global_LightGBM_Tweedie (Refit) | 18.86 | 81.14 | 28510.92 | 33459.94 | -28058.89 | -18.56 |
| 4b. Bottom-Up Total Store (7D) | Global_LightGBM_Tweedie (Val-Stop) | 19.96 | 80.04 | 30178.67 | 34821.99 | -30107.26 | -19.92 |
| 4b. Bottom-Up Total Store (7D) | v3_Direct_7D_Capped_P95 (No Cat) | 25.36 | 74.64 | 38329.08 | 42672.57 | -38329.08 | -25.36 |
