# Báo cáo Kiểm toán Đồng nhất Benchmark `v3.0_clean` & Kết quả v4 Post-Hoc Calibration

## 1. Kiểm toán 3 Điểm Chuẩn Hóa (`v3.0_clean`)

### Điểm 1: Xác minh Mẫu số & Số điểm Đánh giá
- **Full Catalog (`gold_sku_daily.parquet`, `split == "test"`):** `4,714` SKUs (`131,569` cửa sổ 7D).
- **Active Retail Catalog (`is_active_retail_sku == True`):** `3,837` SKUs × `28` origins = **`107,436`** cửa sổ 7D (**`752,052`** điểm ngày $H_1 \dots H_7$).
- **Class A Active Retail (`abc_class == "A"`):** `984` SKUs (`27,552` cửa sổ 7D).
- **Top 50 Canonical SKUs (`is_top50_canonical == True`):** `50` SKUs (`1,400` cửa sổ 7D).
- **3-digit Product Lines (`product_line`):** `114` dòng hàng (`3,192` cửa sổ 7D).
- **Đối chiếu `reports/v3_clean_benchmark/v3_production/v3_production_test_predictions.parquet`:** Khớp 100% (`max diff sum(target_raw_h1..h7) vs target_raw = 0.000000`).
- **Đối chiếu chéo NB09 (`ablation_test_predictions.parquet`):** KHỚP 100% (107,436 cửa sổ 7D & giá trị target_raw).

### Điểm 2 & 3: Giải phẫu 3 Dạng Bias (`Mean 7D Bias` / `Total Sum Bias` / `Relative Bias %`)
| slice | model | n_windows | mean_7d_actual | mean_7d_pred | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_rmse | mean_7d_bias_units | total_sum_bias_units | relative_bias_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Top 50 Canonical (50 SKUs) | v3_Direct_7D_Raw | 1400 | 451.63 | 368.27 | 43.57 | 56.43 | 314.67 | -83.37 | -116714.3 | -18.46 |
| Top 50 Canonical (50 SKUs) | v3_Direct_7D_Capped_P95 | 1400 | 451.63 | 327.06 | 44.73 | 55.27 | 331.29 | -124.57 | -174402.8 | -27.58 |
| Top 50 Canonical (50 SKUs) | v3_XGB_Pooled_Daily | 1400 | 451.63 | 328.01 | 46.9 | 53.1 | 353.32 | -123.63 | -173078.3 | -27.37 |
| Class A Active (984 SKUs) | v3_Direct_7D_Raw | 27552 | 101.16 | 85.7 | 49.61 | 50.39 | 132.34 | -15.47 | -426196.0 | -15.29 |
| Class A Active (984 SKUs) | v3_Direct_7D_Capped_P95 | 27552 | 101.16 | 73.54 | 49.65 | 50.35 | 137.94 | -27.63 | -761231.0 | -27.31 |
| Class A Active (984 SKUs) | v3_XGB_Pooled_Daily | 27552 | 101.16 | 79.96 | 51.07 | 48.93 | 142.15 | -21.2 | -584230.9 | -20.96 |
| Active Catalog (3,837 SKUs) | v3_Direct_7D_Raw | 107436 | 39.4 | 34.57 | 55.22 | 44.78 | 75.18 | -4.83 | -518438.2 | -12.25 |
| Active Catalog (3,837 SKUs) | v3_Direct_7D_Capped_P95 | 107436 | 39.4 | 29.41 | 54.47 | 45.53 | 78.26 | -9.99 | -1073214.3 | -25.36 |
| Active Catalog (3,837 SKUs) | v3_XGB_Pooled_Daily | 107436 | 39.4 | 33.01 | 56.59 | 43.41 | 80.07 | -6.39 | -686102.3 | -16.21 |
| 3-digit Product Line (114 lines) | v3_Direct_7D_Raw | 3192 | 1325.98 | 1163.56 | 22.9 | 77.1 | 693.2 | -162.42 | -518438.2 | -12.25 |
| 3-digit Product Line (114 lines) | v3_Direct_7D_Capped_P95 | 3192 | 1325.98 | 989.76 | 28.89 | 71.11 | 896.97 | -336.22 | -1073214.3 | -25.36 |
| 3-digit Product Line (114 lines) | v3_XGB_Pooled_Daily | 3192 | 1325.98 | 1111.03 | 25.39 | 74.61 | 785.01 | -214.94 | -686102.3 | -16.21 |
| Bottom-Up Total Store (7D) | v3_Direct_7D_Raw | 28 | 151161.57 | 132645.92 | 14.09 | 85.91 | 26701.18 | -18515.65 | -518438.2 | -12.25 |
| Bottom-Up Total Store (7D) | v3_Direct_7D_Capped_P95 | 28 | 151161.57 | 112832.49 | 25.36 | 74.64 | 42672.57 | -38329.08 | -1073214.3 | -25.36 |
| Bottom-Up Total Store (7D) | v3_XGB_Pooled_Daily | 28 | 151161.57 | 126657.92 | 17.46 | 82.54 | 32432.08 | -24503.65 | -686102.3 | -16.21 |

## 2. Kết quả Thực nghiệm v4 Post-Hoc Calibration (Blind Test 28 Ngày)
| slice | model_name | daily_wape_pct | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_rmse | cum_7d_bias_units | cum_7d_rel_bias_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Top 50 Canonical SKUs | v4_DirectCap_Calib_ABC | None | 43.03 | 56.97 | 307.0 | -77.15 | -17.08 |
| 1. Top 50 Canonical SKUs | v4_DirectRaw_Calib_ABC | None | 43.32 | 56.68 | 307.08 | -64.95 | -14.38 |
| 1. Top 50 Canonical SKUs | v3_Direct_7D_Raw (Champion) | None | 43.57 | 56.43 | 314.67 | -83.37 | -18.46 |
| 1. Top 50 Canonical SKUs | v4_DirectRaw_Calib_Affine | None | 43.67 | 56.33 | 316.62 | -89.29 | -19.77 |
| 1. Top 50 Canonical SKUs | v4_DirectRaw_Calib_Global | None | 44.28 | 55.72 | 326.47 | -107.3 | -23.76 |
| 1. Top 50 Canonical SKUs | v3_Direct_7D_Capped_P95 (Base) | None | 44.73 | 55.27 | 331.29 | -124.57 | -27.58 |
| 1. Top 50 Canonical SKUs | v3_XGB_Pooled_Daily (Baseline) | 71.19 | 46.9 | 53.1 | 353.32 | -123.63 | -27.37 |
| 1. Top 50 Canonical SKUs | v4_Pooled_Calib_ABC_H | 70.78 | 50.47 | 49.53 | 383.15 | -172.13 | -38.11 |
| 1. Top 50 Canonical SKUs | v4_Pooled_Calib_H1_H7 | 70.78 | 50.54 | 49.46 | 383.63 | -172.83 | -38.27 |
| 1. Top 50 Canonical SKUs | v4_Pooled_Calib_Affine | 70.73 | 51.02 | 48.98 | 386.37 | -178.71 | -39.57 |
| 2. Class A Active Retail (984 SKUs) | v4_DirectCap_Calib_ABC | None | 49.03 | 50.97 | 133.64 | -22.66 | -22.4 |
| 2. Class A Active Retail (984 SKUs) | v4_DirectRaw_Calib_Affine | None | 49.12 | 50.88 | 133.12 | -19.65 | -19.42 |
| 2. Class A Active Retail (984 SKUs) | v4_DirectRaw_Calib_ABC | None | 49.35 | 50.65 | 134.26 | -20.9 | -20.66 |
| 2. Class A Active Retail (984 SKUs) | v4_DirectRaw_Calib_Global | None | 49.54 | 50.46 | 135.59 | -21.04 | -20.8 |
| 2. Class A Active Retail (984 SKUs) | v3_Direct_7D_Raw (Champion) | None | 49.61 | 50.39 | 132.34 | -15.47 | -15.29 |
| 2. Class A Active Retail (984 SKUs) | v3_Direct_7D_Capped_P95 (Base) | None | 49.65 | 50.35 | 137.94 | -27.63 | -27.31 |
| 2. Class A Active Retail (984 SKUs) | v3_XGB_Pooled_Daily (Baseline) | 80.07 | 51.07 | 48.93 | 142.15 | -21.2 | -20.96 |
| 2. Class A Active Retail (984 SKUs) | v4_Pooled_Calib_ABC_H | 78.04 | 52.51 | 47.49 | 150.7 | -33.16 | -32.78 |
| 2. Class A Active Retail (984 SKUs) | v4_Pooled_Calib_H1_H7 | 78.04 | 52.53 | 47.47 | 150.76 | -33.2 | -32.82 |
| 2. Class A Active Retail (984 SKUs) | v4_Pooled_Calib_Affine | 76.86 | 53.16 | 46.84 | 152.18 | -38.33 | -37.89 |
| 3. Active Retail Catalog (3,837 SKUs) | v4_DirectRaw_Calib_Affine | None | 53.83 | 46.17 | 75.65 | -7.66 | -19.45 |
| 3. Active Retail Catalog (3,837 SKUs) | v4_DirectCap_Calib_ABC | None | 54.19 | 45.81 | 75.94 | -7.82 | -19.84 |
| 3. Active Retail Catalog (3,837 SKUs) | v3_Direct_7D_Capped_P95 (Base) | None | 54.47 | 45.53 | 78.26 | -9.99 | -25.36 |
| 3. Active Retail Catalog (3,837 SKUs) | v4_DirectRaw_Calib_ABC | None | 54.68 | 45.32 | 76.37 | -7.22 | -18.34 |
| 3. Active Retail Catalog (3,837 SKUs) | v4_DirectRaw_Calib_Global | None | 54.85 | 45.15 | 76.9 | -7.07 | -17.95 |
| 3. Active Retail Catalog (3,837 SKUs) | v3_Direct_7D_Raw (Champion) | None | 55.22 | 44.78 | 75.18 | -4.83 | -12.25 |
| 3. Active Retail Catalog (3,837 SKUs) | v3_XGB_Pooled_Daily (Baseline) | 89.86 | 56.59 | 43.41 | 80.07 | -6.39 | -16.21 |
| 3. Active Retail Catalog (3,837 SKUs) | v4_Pooled_Calib_Affine | 83.28 | 56.89 | 43.11 | 85.59 | -14.83 | -37.64 |
| 3. Active Retail Catalog (3,837 SKUs) | v4_Pooled_Calib_ABC_H | 86.79 | 57.03 | 42.97 | 84.65 | -11.33 | -28.76 |
| 3. Active Retail Catalog (3,837 SKUs) | v4_Pooled_Calib_H1_H7 | 86.79 | 57.04 | 42.96 | 84.68 | -11.34 | -28.78 |
| 4a. 3-digit Product Line (114 lines) | v3_Direct_7D_Raw (Champion) | None | 22.9 | 77.1 | 693.2 | -162.42 | -12.25 |
| 4a. 3-digit Product Line (114 lines) | v4_DirectRaw_Calib_Global | None | 24.84 | 75.16 | 768.72 | -238.05 | -17.95 |
| 4a. 3-digit Product Line (114 lines) | v4_DirectRaw_Calib_ABC | None | 25.1 | 74.9 | 781.84 | -243.18 | -18.34 |
| 4a. 3-digit Product Line (114 lines) | v3_XGB_Pooled_Daily (Baseline) | None | 25.39 | 74.61 | 785.01 | -214.94 | -16.21 |
| 4a. 3-digit Product Line (114 lines) | v4_DirectRaw_Calib_Affine | None | 25.4 | 74.6 | 775.31 | -257.94 | -19.45 |
| 4a. 3-digit Product Line (114 lines) | v4_DirectCap_Calib_ABC | None | 25.86 | 74.14 | 806.25 | -263.14 | -19.84 |
| 4a. 3-digit Product Line (114 lines) | v3_Direct_7D_Capped_P95 (Base) | None | 28.89 | 71.11 | 896.97 | -336.22 | -25.36 |
| 4a. 3-digit Product Line (114 lines) | v4_Pooled_Calib_ABC_H | None | 31.99 | 68.01 | 991.67 | -381.29 | -28.76 |
| 4a. 3-digit Product Line (114 lines) | v4_Pooled_Calib_H1_H7 | None | 32.01 | 67.99 | 992.03 | -381.6 | -28.78 |
| 4a. 3-digit Product Line (114 lines) | v4_Pooled_Calib_Affine | None | 38.66 | 61.34 | 1142.72 | -499.06 | -37.64 |
| 4b. Bottom-Up Total Store (7D) | v3_Direct_7D_Raw (Champion) | None | 14.09 | 85.91 | 26701.18 | -18515.65 | -12.25 |
| 4b. Bottom-Up Total Store (7D) | v3_XGB_Pooled_Daily (Baseline) | None | 17.46 | 82.54 | 32432.08 | -24503.65 | -16.21 |
| 4b. Bottom-Up Total Store (7D) | v4_DirectRaw_Calib_Global | None | 18.49 | 81.51 | 33058.49 | -27137.64 | -17.95 |
| 4b. Bottom-Up Total Store (7D) | v4_DirectRaw_Calib_ABC | None | 18.82 | 81.18 | 33507.58 | -27722.27 | -18.34 |
| 4b. Bottom-Up Total Store (7D) | v4_DirectRaw_Calib_Affine | None | 19.83 | 80.17 | 35085.39 | -29405.48 | -19.45 |
| 4b. Bottom-Up Total Store (7D) | v4_DirectCap_Calib_ABC | None | 20.11 | 79.89 | 35564.17 | -29997.39 | -19.84 |
| 4b. Bottom-Up Total Store (7D) | v3_Direct_7D_Capped_P95 (Base) | None | 25.36 | 74.64 | 42672.57 | -38329.08 | -25.36 |
| 4b. Bottom-Up Total Store (7D) | v4_Pooled_Calib_ABC_H | None | 28.76 | 71.24 | 47801.52 | -43467.46 | -28.76 |
| 4b. Bottom-Up Total Store (7D) | v4_Pooled_Calib_H1_H7 | None | 28.78 | 71.22 | 47832.67 | -43502.34 | -28.78 |
| 4b. Bottom-Up Total Store (7D) | v4_Pooled_Calib_Affine | None | 37.64 | 62.36 | 60234.63 | -56892.46 | -37.64 |
