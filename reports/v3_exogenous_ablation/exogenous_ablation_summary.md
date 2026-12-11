# Báo Cáo Thí Nghiệm Bổ Sung Dữ Liệu Ngoại Sinh & Ablation Trên Chuẩn `v3.0_clean`

## 1. Xác Nhận Cấu Trúc Medallion Ngoại Sinh (`external_medallion/`) & Read-Only Dữ Liệu Gốc
- **Dữ liệu gốc (Strictly Read-Only):** `data/2_silver/silver_sales.parquet`, `data/2_silver/dim_product.parquet`, `data/3_gold/gold_sku_daily.parquet` (`3,837` Active Retail SKUs, `114` `product_line`, `48` `FEATURE_COLS`), `reports/v3_clean_benchmark/v3_production/v3_production_test_predictions.parquet`.
- **Bronze (`external_medallion/1_bronze/`):** 4/4 bảng dữ liệu thô (`2009-11-01` → `2011-12-31`).
- **Silver (`external_medallion/2_silver/`):** `external_daily_clean.parquet` (`791 × 14`) & `google_trends_line_daily_clean.parquet` (`114 × 791 = 90,174` dòng, 100% `forward_fill()`, 0 `backward_fill()`).
- **Gold (`external_medallion/3_gold/`):** `exogenous_features_daily.parquet` (4 nhóm `G1..G4` độ trễ chống rò rỉ $\ge 7$ ngày, join không mất mát 100% vào `gold_sku_daily.parquet`).

## 2. Kết Quả Ablation Trên Tập Test Độc Lập 28 Ngày (`2011-11-05` → `2011-12-02`)
| model_family | config | slice | cum_7d_wape_pct | cum_7d_acc_pct | relative_bias_pct | delta_wape_vs_base_pp | delta_rel_bias_vs_base_pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v3_Direct_7D | v3_Baseline (No Exog) | 1. Top 50 Canonical SKUs | 44.69 | 55.31 | -19.71 | 0.0 | 0.0 |
| v3_Direct_7D | v3_Baseline (No Exog) | 2. Active Retail Catalog (3,837 SKUs) | 55.7 | 44.3 | -11.44 | 0.0 | 0.0 |
| v3_Direct_7D | v3_Baseline (No Exog) | 3. 3-digit Product Line (114 lines) | 22.46 | 77.54 | -11.44 | 0.0 | 0.0 |
| v3_Direct_7D | v3_Baseline (No Exog) | 4. Bottom-Up Total Store (7D) | 13.41 | 86.59 | -11.44 | 0.0 | 0.0 |
| v3_Direct_7D | v3 + G1 (UK B2B Calendar) | 1. Top 50 Canonical SKUs | 45.67 | 54.33 | -22.33 | 0.98 | -2.62 |
| v3_Direct_7D | v3 + G1 (UK B2B Calendar) | 2. Active Retail Catalog (3,837 SKUs) | 55.82 | 44.18 | -12.19 | 0.12 | -0.75 |
| v3_Direct_7D | v3 + G1 (UK B2B Calendar) | 3. 3-digit Product Line (114 lines) | 22.59 | 77.41 | -12.19 | 0.13 | -0.75 |
| v3_Direct_7D | v3 + G1 (UK B2B Calendar) | 4. Bottom-Up Total Store (7D) | 13.62 | 86.38 | -12.19 | 0.21 | -0.75 |
| v3_Direct_7D | v3 + G1 + G2 (+ Google Trends) | 1. Top 50 Canonical SKUs | 45.05 | 54.95 | -19.44 | 0.36 | 0.27 |
| v3_Direct_7D | v3 + G1 + G2 (+ Google Trends) | 2. Active Retail Catalog (3,837 SKUs) | 55.43 | 44.57 | -11.13 | -0.27 | 0.31 |
| v3_Direct_7D | v3 + G1 + G2 (+ Google Trends) | 3. 3-digit Product Line (114 lines) | 21.82 | 78.18 | -11.13 | -0.64 | 0.31 |
| v3_Direct_7D | v3 + G1 + G2 (+ Google Trends) | 4. Bottom-Up Total Store (7D) | 12.17 | 87.83 | -11.13 | -1.24 | 0.31 |
| v3_Direct_7D | v3 + G1 + G2 + G3 (+ GBP FX) | 1. Top 50 Canonical SKUs | 45.01 | 54.99 | -20.31 | 0.32 | -0.6 |
| v3_Direct_7D | v3 + G1 + G2 + G3 (+ GBP FX) | 2. Active Retail Catalog (3,837 SKUs) | 55.63 | 44.37 | -11.29 | -0.07 | 0.15 |
| v3_Direct_7D | v3 + G1 + G2 + G3 (+ GBP FX) | 3. 3-digit Product Line (114 lines) | 22.52 | 77.48 | -11.29 | 0.06 | 0.15 |
| v3_Direct_7D | v3 + G1 + G2 + G3 (+ GBP FX) | 4. Bottom-Up Total Store (7D) | 13.11 | 86.89 | -11.29 | -0.3 | 0.15 |
| v3_Direct_7D | v3 + All (G1+G2+G3+G4 Weather) | 1. Top 50 Canonical SKUs | 45.05 | 54.95 | -19.65 | 0.36 | 0.06 |
| v3_Direct_7D | v3 + All (G1+G2+G3+G4 Weather) | 2. Active Retail Catalog (3,837 SKUs) | 55.52 | 44.48 | -11.34 | -0.18 | 0.1 |
| v3_Direct_7D | v3 + All (G1+G2+G3+G4 Weather) | 3. 3-digit Product Line (114 lines) | 21.86 | 78.14 | -11.34 | -0.6 | 0.1 |
| v3_Direct_7D | v3 + All (G1+G2+G3+G4 Weather) | 4. Bottom-Up Total Store (7D) | 12.29 | 87.71 | -11.34 | -1.12 | 0.1 |
| v3_Direct_7D | Drop-G1 (All - Calendar) | 1. Top 50 Canonical SKUs | 46.18 | 53.82 | -22.51 | 1.49 | -2.8 |
| v3_Direct_7D | Drop-G1 (All - Calendar) | 2. Active Retail Catalog (3,837 SKUs) | 56.22 | 43.78 | -11.7 | 0.52 | -0.26 |
| v3_Direct_7D | Drop-G1 (All - Calendar) | 3. 3-digit Product Line (114 lines) | 23.19 | 76.81 | -11.7 | 0.73 | -0.26 |
| v3_Direct_7D | Drop-G1 (All - Calendar) | 4. Bottom-Up Total Store (7D) | 13.92 | 86.08 | -11.7 | 0.51 | -0.26 |
| v3_Direct_7D | Drop-G2 (All - Google Trends) | 1. Top 50 Canonical SKUs | 45.22 | 54.78 | -19.77 | 0.53 | -0.06 |
| v3_Direct_7D | Drop-G2 (All - Google Trends) | 2. Active Retail Catalog (3,837 SKUs) | 55.54 | 44.46 | -11.64 | -0.16 | -0.2 |
| v3_Direct_7D | Drop-G2 (All - Google Trends) | 3. 3-digit Product Line (114 lines) | 22.22 | 77.78 | -11.64 | -0.24 | -0.2 |
| v3_Direct_7D | Drop-G2 (All - Google Trends) | 4. Bottom-Up Total Store (7D) | 13.32 | 86.68 | -11.64 | -0.09 | -0.2 |
| v3_Direct_7D | Drop-G3 (All - GBP FX) | 1. Top 50 Canonical SKUs | 45.48 | 54.52 | -21.24 | 0.79 | -1.53 |
| v3_Direct_7D | Drop-G3 (All - GBP FX) | 2. Active Retail Catalog (3,837 SKUs) | 55.67 | 44.33 | -11.81 | -0.03 | -0.37 |
| v3_Direct_7D | Drop-G3 (All - GBP FX) | 3. 3-digit Product Line (114 lines) | 22.54 | 77.46 | -11.81 | 0.08 | -0.37 |
| v3_Direct_7D | Drop-G3 (All - GBP FX) | 4. Bottom-Up Total Store (7D) | 13.42 | 86.58 | -11.81 | 0.01 | -0.37 |
| v3_Direct_7D | Drop-G4 (All - Weather) | 1. Top 50 Canonical SKUs | 45.01 | 54.99 | -20.31 | 0.32 | -0.6 |
| v3_Direct_7D | Drop-G4 (All - Weather) | 2. Active Retail Catalog (3,837 SKUs) | 55.63 | 44.37 | -11.29 | -0.07 | 0.15 |
| v3_Direct_7D | Drop-G4 (All - Weather) | 3. 3-digit Product Line (114 lines) | 22.52 | 77.48 | -11.29 | 0.06 | 0.15 |
| v3_Direct_7D | Drop-G4 (All - Weather) | 4. Bottom-Up Total Store (7D) | 13.11 | 86.89 | -11.29 | -0.3 | 0.15 |
| v3_Direct_7D | v3 + G2 only (Google Trends) | 1. Top 50 Canonical SKUs | 46.12 | 53.88 | -23.26 | 1.43 | -3.55 |
| v3_Direct_7D | v3 + G2 only (Google Trends) | 2. Active Retail Catalog (3,837 SKUs) | 55.99 | 44.01 | -12.71 | 0.29 | -1.27 |
| v3_Direct_7D | v3 + G2 only (Google Trends) | 3. 3-digit Product Line (114 lines) | 23.2 | 76.8 | -12.71 | 0.74 | -1.27 |
| v3_Direct_7D | v3 + G2 only (Google Trends) | 4. Bottom-Up Total Store (7D) | 14.19 | 85.81 | -12.71 | 0.78 | -1.27 |
| v3_Direct_7D | v3 + G3 only (GBP FX) | 1. Top 50 Canonical SKUs | 44.63 | 55.37 | -18.84 | -0.06 | 0.87 |
| v3_Direct_7D | v3 + G3 only (GBP FX) | 2. Active Retail Catalog (3,837 SKUs) | 55.97 | 44.03 | -10.78 | 0.27 | 0.66 |
| v3_Direct_7D | v3 + G3 only (GBP FX) | 3. 3-digit Product Line (114 lines) | 22.84 | 77.16 | -10.78 | 0.38 | 0.66 |
| v3_Direct_7D | v3 + G3 only (GBP FX) | 4. Bottom-Up Total Store (7D) | 13.4 | 86.6 | -10.78 | -0.01 | 0.66 |
| v3_Direct_7D | v3 + G4 only (UK Weather) | 1. Top 50 Canonical SKUs | 44.89 | 55.11 | -19.81 | 0.2 | -0.1 |
| v3_Direct_7D | v3 + G4 only (UK Weather) | 2. Active Retail Catalog (3,837 SKUs) | 55.66 | 44.34 | -11.74 | -0.04 | -0.3 |
| v3_Direct_7D | v3 + G4 only (UK Weather) | 3. 3-digit Product Line (114 lines) | 22.61 | 77.39 | -11.74 | 0.15 | -0.3 |
| v3_Direct_7D | v3 + G4 only (UK Weather) | 4. Bottom-Up Total Store (7D) | 13.59 | 86.41 | -11.74 | 0.18 | -0.3 |
| v3_XGB_Pooled_Daily | v3_Baseline (No Exog) | 1. Top 50 Canonical SKUs | 48.14 | 51.86 | -22.96 | 0.0 | 0.0 |
| v3_XGB_Pooled_Daily | v3_Baseline (No Exog) | 2. Active Retail Catalog (3,837 SKUs) | 57.9 | 42.1 | -13.02 | 0.0 | 0.0 |
| v3_XGB_Pooled_Daily | v3_Baseline (No Exog) | 3. 3-digit Product Line (114 lines) | 25.29 | 74.71 | -13.02 | 0.0 | 0.0 |
| v3_XGB_Pooled_Daily | v3_Baseline (No Exog) | 4. Bottom-Up Total Store (7D) | 16.12 | 83.88 | -13.02 | 0.0 | 0.0 |
| v3_XGB_Pooled_Daily | v3 + G1 (UK B2B Calendar) | 1. Top 50 Canonical SKUs | 50.53 | 49.47 | -27.75 | 2.39 | -4.79 |
| v3_XGB_Pooled_Daily | v3 + G1 (UK B2B Calendar) | 2. Active Retail Catalog (3,837 SKUs) | 57.05 | 42.95 | -14.52 | -0.85 | -1.5 |
| v3_XGB_Pooled_Daily | v3 + G1 (UK B2B Calendar) | 3. 3-digit Product Line (114 lines) | 23.56 | 76.44 | -14.52 | -1.73 | -1.5 |
| v3_XGB_Pooled_Daily | v3 + G1 (UK B2B Calendar) | 4. Bottom-Up Total Store (7D) | 14.91 | 85.09 | -14.52 | -1.21 | -1.5 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 (+ Google Trends) | 1. Top 50 Canonical SKUs | 51.08 | 48.92 | -32.68 | 2.94 | -9.72 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 (+ Google Trends) | 2. Active Retail Catalog (3,837 SKUs) | 56.37 | 43.63 | -22.56 | -1.53 | -9.54 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 (+ Google Trends) | 3. 3-digit Product Line (114 lines) | 27.4 | 72.6 | -22.56 | 2.11 | -9.54 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 (+ Google Trends) | 4. Bottom-Up Total Store (7D) | 22.56 | 77.44 | -22.56 | 6.44 | -9.54 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 + G3 (+ GBP FX) | 1. Top 50 Canonical SKUs | 50.99 | 49.01 | -29.89 | 2.85 | -6.93 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 + G3 (+ GBP FX) | 2. Active Retail Catalog (3,837 SKUs) | 56.86 | 43.14 | -17.29 | -1.04 | -4.27 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 + G3 (+ GBP FX) | 3. 3-digit Product Line (114 lines) | 24.57 | 75.43 | -17.29 | -0.72 | -4.27 |
| v3_XGB_Pooled_Daily | v3 + G1 + G2 + G3 (+ GBP FX) | 4. Bottom-Up Total Store (7D) | 17.49 | 82.51 | -17.29 | 1.37 | -4.27 |
| v3_XGB_Pooled_Daily | v3 + All (G1+G2+G3+G4 Weather) | 1. Top 50 Canonical SKUs | 50.06 | 49.94 | -27.73 | 1.92 | -4.77 |
| v3_XGB_Pooled_Daily | v3 + All (G1+G2+G3+G4 Weather) | 2. Active Retail Catalog (3,837 SKUs) | 56.88 | 43.12 | -15.53 | -1.02 | -2.51 |
| v3_XGB_Pooled_Daily | v3 + All (G1+G2+G3+G4 Weather) | 3. 3-digit Product Line (114 lines) | 23.97 | 76.03 | -15.53 | -1.32 | -2.51 |
| v3_XGB_Pooled_Daily | v3 + All (G1+G2+G3+G4 Weather) | 4. Bottom-Up Total Store (7D) | 15.9 | 84.1 | -15.53 | -0.22 | -2.51 |
| v3_XGB_Pooled_Daily | Drop-G1 (All - Calendar) | 1. Top 50 Canonical SKUs | 50.3 | 49.7 | -27.81 | 2.16 | -4.85 |
| v3_XGB_Pooled_Daily | Drop-G1 (All - Calendar) | 2. Active Retail Catalog (3,837 SKUs) | 58.14 | 41.86 | -12.39 | 0.24 | 0.63 |
| v3_XGB_Pooled_Daily | Drop-G1 (All - Calendar) | 3. 3-digit Product Line (114 lines) | 24.39 | 75.61 | -12.39 | -0.9 | 0.63 |
| v3_XGB_Pooled_Daily | Drop-G1 (All - Calendar) | 4. Bottom-Up Total Store (7D) | 14.79 | 85.21 | -12.39 | -1.33 | 0.63 |
| v3_XGB_Pooled_Daily | Drop-G2 (All - Google Trends) | 1. Top 50 Canonical SKUs | 49.72 | 50.28 | -28.82 | 1.58 | -5.86 |
| v3_XGB_Pooled_Daily | Drop-G2 (All - Google Trends) | 2. Active Retail Catalog (3,837 SKUs) | 56.9 | 43.1 | -16.32 | -1.0 | -3.3 |
| v3_XGB_Pooled_Daily | Drop-G2 (All - Google Trends) | 3. 3-digit Product Line (114 lines) | 24.16 | 75.84 | -16.32 | -1.13 | -3.3 |
| v3_XGB_Pooled_Daily | Drop-G2 (All - Google Trends) | 4. Bottom-Up Total Store (7D) | 16.34 | 83.66 | -16.32 | 0.22 | -3.3 |
| v3_XGB_Pooled_Daily | Drop-G3 (All - GBP FX) | 1. Top 50 Canonical SKUs | 50.98 | 49.02 | -31.79 | 2.84 | -8.83 |
| v3_XGB_Pooled_Daily | Drop-G3 (All - GBP FX) | 2. Active Retail Catalog (3,837 SKUs) | 57.05 | 42.95 | -17.95 | -0.85 | -4.93 |
| v3_XGB_Pooled_Daily | Drop-G3 (All - GBP FX) | 3. 3-digit Product Line (114 lines) | 25.13 | 74.87 | -17.95 | -0.16 | -4.93 |
| v3_XGB_Pooled_Daily | Drop-G3 (All - GBP FX) | 4. Bottom-Up Total Store (7D) | 17.96 | 82.04 | -17.95 | 1.84 | -4.93 |
| v3_XGB_Pooled_Daily | Drop-G4 (All - Weather) | 1. Top 50 Canonical SKUs | 50.99 | 49.01 | -29.89 | 2.85 | -6.93 |
| v3_XGB_Pooled_Daily | Drop-G4 (All - Weather) | 2. Active Retail Catalog (3,837 SKUs) | 56.86 | 43.14 | -17.29 | -1.04 | -4.27 |
| v3_XGB_Pooled_Daily | Drop-G4 (All - Weather) | 3. 3-digit Product Line (114 lines) | 24.57 | 75.43 | -17.29 | -0.72 | -4.27 |
| v3_XGB_Pooled_Daily | Drop-G4 (All - Weather) | 4. Bottom-Up Total Store (7D) | 17.49 | 82.51 | -17.29 | 1.37 | -4.27 |
| v3_XGB_Pooled_Daily | v3 + G2 only (Google Trends) | 1. Top 50 Canonical SKUs | 49.73 | 50.27 | -26.1 | 1.59 | -3.14 |
| v3_XGB_Pooled_Daily | v3 + G2 only (Google Trends) | 2. Active Retail Catalog (3,837 SKUs) | 58.03 | 41.97 | -13.45 | 0.13 | -0.43 |
| v3_XGB_Pooled_Daily | v3 + G2 only (Google Trends) | 3. 3-digit Product Line (114 lines) | 25.4 | 74.6 | -13.45 | 0.11 | -0.43 |
| v3_XGB_Pooled_Daily | v3 + G2 only (Google Trends) | 4. Bottom-Up Total Store (7D) | 16.26 | 83.74 | -13.45 | 0.14 | -0.43 |
| v3_XGB_Pooled_Daily | v3 + G3 only (GBP FX) | 1. Top 50 Canonical SKUs | 49.76 | 50.24 | -25.59 | 1.62 | -2.63 |
| v3_XGB_Pooled_Daily | v3 + G3 only (GBP FX) | 2. Active Retail Catalog (3,837 SKUs) | 58.71 | 41.29 | -8.6 | 0.81 | 4.42 |
| v3_XGB_Pooled_Daily | v3 + G3 only (GBP FX) | 3. 3-digit Product Line (114 lines) | 23.51 | 76.49 | -8.6 | -1.78 | 4.42 |
| v3_XGB_Pooled_Daily | v3 + G3 only (GBP FX) | 4. Bottom-Up Total Store (7D) | 13.02 | 86.98 | -8.6 | -3.1 | 4.42 |
| v3_XGB_Pooled_Daily | v3 + G4 only (UK Weather) | 1. Top 50 Canonical SKUs | 47.97 | 52.03 | -21.09 | -0.17 | 1.87 |
| v3_XGB_Pooled_Daily | v3 + G4 only (UK Weather) | 2. Active Retail Catalog (3,837 SKUs) | 58.18 | 41.82 | -10.52 | 0.28 | 2.5 |
| v3_XGB_Pooled_Daily | v3 + G4 only (UK Weather) | 3. 3-digit Product Line (114 lines) | 24.93 | 75.07 | -10.52 | -0.36 | 2.5 |
| v3_XGB_Pooled_Daily | v3 + G4 only (UK Weather) | 4. Bottom-Up Total Store (7D) | 15.74 | 84.26 | -10.52 | -0.38 | 2.5 |

## 3. Drop-One-Group Marginal Impact (`All - Drop_g`)
| model_family | exog_group | slice | marginal_delta_wape_pp | marginal_delta_abs_bias_pp | verdict_slice |
| --- | --- | --- | --- | --- | --- |
| v3_Direct_7D | G1 — UK B2B Calendar | 1. Top 50 Canonical SKUs | -1.13 | -2.86 | IMPROVES |
| v3_Direct_7D | G1 — UK B2B Calendar | 2. Active Retail Catalog (3,837 SKUs) | -0.7 | -0.36 | IMPROVES |
| v3_Direct_7D | G1 — UK B2B Calendar | 3. 3-digit Product Line (114 lines) | -1.33 | -0.36 | IMPROVES |
| v3_Direct_7D | G1 — UK B2B Calendar | 4. Bottom-Up Total Store (7D) | -1.63 | -0.36 | IMPROVES |
| v3_Direct_7D | G2 — Google Trends | 1. Top 50 Canonical SKUs | -0.17 | -0.12 | IMPROVES |
| v3_Direct_7D | G2 — Google Trends | 2. Active Retail Catalog (3,837 SKUs) | -0.02 | -0.3 | IMPROVES |
| v3_Direct_7D | G2 — Google Trends | 3. 3-digit Product Line (114 lines) | -0.36 | -0.3 | IMPROVES |
| v3_Direct_7D | G2 — Google Trends | 4. Bottom-Up Total Store (7D) | -1.03 | -0.3 | IMPROVES |
| v3_Direct_7D | G3 — GBP/EUR FX | 1. Top 50 Canonical SKUs | -0.43 | -1.59 | IMPROVES |
| v3_Direct_7D | G3 — GBP/EUR FX | 2. Active Retail Catalog (3,837 SKUs) | -0.15 | -0.47 | IMPROVES |
| v3_Direct_7D | G3 — GBP/EUR FX | 3. 3-digit Product Line (114 lines) | -0.68 | -0.47 | IMPROVES |
| v3_Direct_7D | G3 — GBP/EUR FX | 4. Bottom-Up Total Store (7D) | -1.13 | -0.47 | IMPROVES |
| v3_Direct_7D | G4 — UK Weather | 1. Top 50 Canonical SKUs | 0.04 | -0.66 | DEGRADES |
| v3_Direct_7D | G4 — UK Weather | 2. Active Retail Catalog (3,837 SKUs) | -0.11 | 0.05 | IMPROVES |
| v3_Direct_7D | G4 — UK Weather | 3. 3-digit Product Line (114 lines) | -0.66 | 0.05 | IMPROVES |
| v3_Direct_7D | G4 — UK Weather | 4. Bottom-Up Total Store (7D) | -0.82 | 0.05 | IMPROVES |
| v3_XGB_Pooled_Daily | G1 — UK B2B Calendar | 1. Top 50 Canonical SKUs | -0.24 | -0.08 | IMPROVES |
| v3_XGB_Pooled_Daily | G1 — UK B2B Calendar | 2. Active Retail Catalog (3,837 SKUs) | -1.26 | 3.14 | IMPROVES |
| v3_XGB_Pooled_Daily | G1 — UK B2B Calendar | 3. 3-digit Product Line (114 lines) | -0.42 | 3.14 | IMPROVES |
| v3_XGB_Pooled_Daily | G1 — UK B2B Calendar | 4. Bottom-Up Total Store (7D) | 1.11 | 3.14 | DEGRADES |
| v3_XGB_Pooled_Daily | G2 — Google Trends | 1. Top 50 Canonical SKUs | 0.34 | -1.09 | DEGRADES |
| v3_XGB_Pooled_Daily | G2 — Google Trends | 2. Active Retail Catalog (3,837 SKUs) | -0.02 | -0.79 | IMPROVES |
| v3_XGB_Pooled_Daily | G2 — Google Trends | 3. 3-digit Product Line (114 lines) | -0.19 | -0.79 | IMPROVES |
| v3_XGB_Pooled_Daily | G2 — Google Trends | 4. Bottom-Up Total Store (7D) | -0.44 | -0.79 | IMPROVES |
| v3_XGB_Pooled_Daily | G3 — GBP/EUR FX | 1. Top 50 Canonical SKUs | -0.92 | -4.06 | IMPROVES |
| v3_XGB_Pooled_Daily | G3 — GBP/EUR FX | 2. Active Retail Catalog (3,837 SKUs) | -0.17 | -2.42 | IMPROVES |
| v3_XGB_Pooled_Daily | G3 — GBP/EUR FX | 3. 3-digit Product Line (114 lines) | -1.16 | -2.42 | IMPROVES |
| v3_XGB_Pooled_Daily | G3 — GBP/EUR FX | 4. Bottom-Up Total Store (7D) | -2.06 | -2.42 | IMPROVES |
| v3_XGB_Pooled_Daily | G4 — UK Weather | 1. Top 50 Canonical SKUs | -0.93 | -2.16 | IMPROVES |
| v3_XGB_Pooled_Daily | G4 — UK Weather | 2. Active Retail Catalog (3,837 SKUs) | 0.02 | -1.76 | DEGRADES |
| v3_XGB_Pooled_Daily | G4 — UK Weather | 3. 3-digit Product Line (114 lines) | -0.6 | -1.76 | IMPROVES |
| v3_XGB_Pooled_Daily | G4 — UK Weather | 4. Bottom-Up Total Store (7D) | -1.59 | -1.76 | IMPROVES |
