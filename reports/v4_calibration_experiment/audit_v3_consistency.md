# Báo cáo Kiểm toán Đồng nhất Benchmark v3 & Kết quả v4 Post-Hoc Calibration

## 1. Kiểm toán 3 Điểm Bất Nhất của v3

### Điểm 1: Xác minh Mẫu số & Số điểm Đánh giá (`187,964` vs `193,648`)
- Phép nhân chính xác của **959 Active Retail SKUs × 28 origins × 7 horizons = `187,964` điểm** (chênh `252` điểm so với con số `188,216` ước tính trong đề bài; `188,216` không chia hết cho `28 × 7 = 196`).
- **Full Catalog (`988` SKUs):** `988 × 28 × 7 = 193,648` điểm (nhiều hơn Active Catalog đúng `29 SKUs × 196 = 5,684` điểm).
- **Top 50 Active Retail SKUs:** `50 × 28 × 7 = 9,800` điểm (`1,400` cửa sổ 7 ngày).
- Cả `reports/model_comparison_7d_v3/predictions/v3_pooled_test_predictions.parquet` (sau lọc Active) và `reports/ablation_global_v4_pilot/ablation_test_predictions.parquet` đều khớp tuyệt đối `187,964` dòng và giá trị `y_retail`.

### Điểm 2: Đối chiếu Protocol `v3_Direct_7D_Benchmark` vs. `v3_XGB_Tweedie_Retail`
- **28 `forecast_origin` (`2011-11-05` $ightarrow$ `2011-12-02`) & target `y_retail_7d` (`26,852` cửa sổ Active):** **TRÙNG KHỚP 100%** (sai khác $< 10^-4$).
- **Danh sách Top 50 SKUs:** Trùng **`48/50` SKUs** giữa bảng xếp hạng chuẩn `v3_sku_active_catalog_profile.csv` (`2009-12-01..2011-09-30` ngày mở cửa) và thứ hạng nội bộ của `Model C Direct 7D` (`2009-12-29..2011-09-23` tổng `y_7d`). Sai khác nhỏ: `['21094', '21181']` vs `['22417', '22423']`. Bảng chuẩn hóa bên dưới đã quy về **duy nhất 1 tập Top 50 Canonical** và tính bổ sung đầy đủ `7D RMSE`, `7D Bias`, `7D Relative Bias %` cho `v3_Direct_7D`.

### Điểm 3: Giải phẫu Quy mô & Đơn vị của `7D Bias = -156.61`
| slice | model | n_windows | mean_7d_actual | mean_7d_pred | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_rmse | mean_7d_bias_units | total_sum_bias_units | relative_bias_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Top 50 Canonical (Profile) | v3_XGB_Tweedie_Retail (Pooled) | 1400 | 737.21 | 580.6 | 35.97 | 64.03 | 404.36 | -156.61 | -219259.6 | -21.24 |
| Top 50 Canonical (Profile) | v3_Direct_7D (Model C) | 1400 | 737.21 | 618.96 | 34.52 | 65.48 | 391.7 | -118.25 | -165545.8 | -16.04 |
| Class A Active (406 SKUs) | v3_XGB_Tweedie_Retail (Pooled) | 11368 | 269.57 | 225.59 | 36.4 | 63.6 | 180.46 | -43.99 | -500026.3 | -16.32 |
| Class A Active (406 SKUs) | v3_Direct_7D (Model C) | 11368 | 269.57 | 241.44 | 35.52 | 64.48 | 174.6 | -28.14 | -319839.7 | -10.44 |
| Active Catalog (959 SKUs) | v3_XGB_Tweedie_Retail (Pooled) | 26852 | 141.92 | 118.73 | 38.92 | 61.08 | 121.27 | -23.19 | -622600.5 | -16.34 |
| Active Catalog (959 SKUs) | v3_Direct_7D (Model C) | 26852 | 141.92 | 128.37 | 38.38 | 61.62 | 117.73 | -13.55 | -363760.4 | -9.55 |
| Top 50 Direct-7D Rank (NB14) | v3_Direct_7D (Model C) | 1400 | 737.21 | 620.1 | 34.19 | 65.81 | 390.49 | -117.11 | -163949.4 | -15.89 |

- `7D Bias = -156.61` có đơn vị là **units / tuần / SKU** (`Mean 7D Bias per (SKU, Origin)`).
- Vì sản lượng thực tế trung bình của một mã Top 50 là **`737.21` units/tuần**, mức lệch `-156.61` tương đương **`Relative Bias = -21.24%`** (`Total Bias = -219,259.6` units trên toàn tập Test).
- Trên toàn bộ `959` Active Retail SKUs, `Relative Bias = -16.34%` (trong khi `v3_Direct_7D` lệch `-9.55%` toàn kho và `-16.04%` trên Top 50 Canonical).

## 2. Kết quả Thực nghiệm v4 Post-Hoc Calibration (Blind Test 28 Ngày)
| slice | model_name | daily_wape_pct | cum_7d_wape_pct | cum_7d_acc_pct | cum_7d_rmse | cum_7d_bias_units | cum_7d_rel_bias_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Top 50 Active Retail SKUs | v3_Direct_7D (Audited) | None | 34.52 | 65.48 | 391.7 | -118.25 | -16.04 |
| 1. Top 50 Active Retail SKUs | v3_XGB_Tweedie_Retail (Baseline) | 61.58 | 35.97 | 64.03 | 404.36 | -156.61 | -21.24 |
| 1. Top 50 Active Retail SKUs | v4_XGB_Calib_Affine | 61.53 | 36.01 | 63.99 | 403.38 | -155.28 | -21.06 |
| 1. Top 50 Active Retail SKUs | v4_XGB_Calib_ABC_H | 62.34 | 38.35 | 61.65 | 430.33 | -207.76 | -28.18 |
| 1. Top 50 Active Retail SKUs | v4_LGBM_Calib_Affine | 64.05 | 39.0 | 61.0 | 434.32 | -214.52 | -29.1 |
| 1. Top 50 Active Retail SKUs | v3_LGBM_Tweedie_Retail (Baseline) | 64.32 | 39.29 | 60.71 | 438.28 | -217.46 | -29.5 |
| 1. Top 50 Active Retail SKUs | v4_XGB_Calib_H1_H7 | 62.86 | 39.86 | 60.14 | 444.52 | -231.66 | -31.42 |
| 1. Top 50 Active Retail SKUs | v4_LGBM_Calib_ABC_H | 65.52 | 42.41 | 57.59 | 465.95 | -258.05 | -35.0 |
| 1. Top 50 Active Retail SKUs | v4_LGBM_Calib_H1_H7 | 66.58 | 45.0 | 55.0 | 488.08 | -288.01 | -39.07 |
| 2. Class A Active Retail (406 SKUs) | v3_Direct_7D (Audited) | None | 35.52 | 64.48 | 174.6 | -28.14 | -10.44 |
| 2. Class A Active Retail (406 SKUs) | v3_XGB_Tweedie_Retail (Baseline) | 64.98 | 36.4 | 63.6 | 180.46 | -43.99 | -16.32 |
| 2. Class A Active Retail (406 SKUs) | v4_XGB_Calib_Affine | 64.62 | 37.11 | 62.89 | 181.65 | -51.93 | -19.26 |
| 2. Class A Active Retail (406 SKUs) | v4_XGB_Calib_ABC_H | 65.19 | 38.08 | 61.92 | 190.7 | -62.59 | -23.22 |
| 2. Class A Active Retail (406 SKUs) | v3_LGBM_Tweedie_Retail (Baseline) | 66.49 | 38.51 | 61.49 | 193.66 | -63.31 | -23.49 |
| 2. Class A Active Retail (406 SKUs) | v4_LGBM_Calib_Affine | 66.06 | 39.38 | 60.62 | 194.09 | -71.54 | -26.54 |
| 2. Class A Active Retail (406 SKUs) | v4_XGB_Calib_H1_H7 | 65.51 | 39.48 | 60.52 | 197.22 | -73.15 | -27.13 |
| 2. Class A Active Retail (406 SKUs) | v4_LGBM_Calib_ABC_H | 67.23 | 41.43 | 58.57 | 206.8 | -81.9 | -30.38 |
| 2. Class A Active Retail (406 SKUs) | v4_LGBM_Calib_H1_H7 | 67.86 | 43.33 | 56.67 | 215.62 | -91.31 | -33.87 |
| 3. Active Retail Catalog (959 SKUs) | v3_Direct_7D (Audited) | None | 38.38 | 61.62 | 117.73 | -13.55 | -9.55 |
| 3. Active Retail Catalog (959 SKUs) | v3_XGB_Tweedie_Retail (Baseline) | 69.93 | 38.92 | 61.08 | 121.27 | -23.19 | -16.34 |
| 3. Active Retail Catalog (959 SKUs) | v4_XGB_Calib_ABC_H | 69.8 | 40.77 | 59.23 | 128.05 | -34.55 | -24.34 |
| 3. Active Retail Catalog (959 SKUs) | v3_LGBM_Tweedie_Retail (Baseline) | 71.23 | 40.78 | 59.22 | 129.69 | -32.21 | -22.7 |
| 3. Active Retail Catalog (959 SKUs) | v4_XGB_Calib_Affine | 68.76 | 40.87 | 59.13 | 122.85 | -33.24 | -23.43 |
| 3. Active Retail Catalog (959 SKUs) | v4_XGB_Calib_H1_H7 | 70.09 | 41.79 | 58.21 | 132.11 | -38.53 | -27.15 |
| 3. Active Retail Catalog (959 SKUs) | v4_LGBM_Calib_Affine | 69.98 | 43.19 | 56.81 | 130.93 | -43.09 | -30.36 |
| 3. Active Retail Catalog (959 SKUs) | v4_LGBM_Calib_ABC_H | 71.59 | 43.74 | 56.26 | 138.41 | -43.44 | -30.61 |
| 3. Active Retail Catalog (959 SKUs) | v4_LGBM_Calib_H1_H7 | 72.11 | 45.19 | 54.81 | 143.95 | -47.1 | -33.19 |
| 4. Bottom-Up Total Store (7D) | v3_Direct_7D (Audited) | None | 13.62 | 86.38 | 26328.02 | -12991.44 | -9.55 |
| 4. Bottom-Up Total Store (7D) | v3_XGB_Tweedie_Retail (Baseline) | None | 16.84 | 83.16 | 32100.66 | -22235.73 | -16.34 |
| 4. Bottom-Up Total Store (7D) | v3_LGBM_Tweedie_Retail (Baseline) | None | 22.7 | 77.3 | 36684.21 | -30892.36 | -22.7 |
| 4. Bottom-Up Total Store (7D) | v4_XGB_Calib_Affine | None | 23.43 | 76.57 | 39626.86 | -31881.88 | -23.43 |
| 4. Bottom-Up Total Store (7D) | v4_XGB_Calib_ABC_H | None | 24.34 | 75.66 | 39476.5 | -33129.65 | -24.34 |
| 4. Bottom-Up Total Store (7D) | v4_XGB_Calib_H1_H7 | None | 27.15 | 72.85 | 42442.12 | -36954.46 | -27.15 |
| 4. Bottom-Up Total Store (7D) | v4_LGBM_Calib_Affine | None | 30.36 | 69.64 | 45996.97 | -41321.52 | -30.36 |
| 4. Bottom-Up Total Store (7D) | v4_LGBM_Calib_ABC_H | None | 30.61 | 69.39 | 45590.88 | -41658.18 | -30.61 |
| 4. Bottom-Up Total Store (7D) | v4_LGBM_Calib_H1_H7 | None | 33.19 | 66.81 | 48684.42 | -45172.27 | -33.19 |
