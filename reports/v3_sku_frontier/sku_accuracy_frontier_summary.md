# SKU Accuracy Frontier (`v3.0_clean`): 7D vs. 14D vs. 28D & Phân tầng Ổn định AX

- **Dữ liệu đầu vào (Read-Only):** `data/2_silver/silver_sales.parquet` & `data/3_gold/gold_sku_daily.parquet` (`3,837` Active Retail SKUs, `48` `FEATURE_COLS`).
- **Top 50 Canonical SKUs (Direct):** Daily = `28.81%` → 7D = `55.71%` → 14D = `59.53%` → 28D = `60.87%`.
- **Top 50 — Nhóm AX (14 SKUs, CV ≤ 0.50 trên Train):** Daily = `39.13%` → 7D = `69.41%` → 14D = `71.00%` → 28D = `68.08%`.
- **Active Retail Catalog (3,837 SKUs):** Daily = `10.14%` → 7D = `44.23%` → 14D = `51.69%` → 28D = `56.27%`.

## Bảng Tổng Hợp Đầy Đủ (`sku_accuracy_frontier_summary.csv`)
| granularity | horizon_days | method | n_skus | n_windows | mean_actual | wape_pct | accuracy_pct | rmse | mean_bias_units | relative_bias_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Active Retail Catalog (3,837 SKUs) | 1 | v3_XGB_Pooled_Daily | 3837 | 752052 | 5.63 | 89.86 | 10.14 | 22.49 | -0.91 | -16.21 |
| Active Retail Catalog (3,837 SKUs) | 7 | v3_Direct_7D_Raw_Frozen | 3837 | 107436 | 39.4 | 55.22 | 44.78 | 75.18 | -4.83 | -12.25 |
| Active Retail Catalog (3,837 SKUs) | 7 | Direct_7D_Tweedie | 3837 | 107436 | 39.4 | 55.77 | 44.23 | 76.07 | -4.19 | -10.63 |
| Active Retail Catalog (3,837 SKUs) | 14 | RolledUp_from_Direct_7D | 3837 | 7674 | 78.53 | 43.09 | 56.91 | 138.46 | -11.26 | -14.34 |
| Active Retail Catalog (3,837 SKUs) | 14 | RolledUp_from_v3_Raw_Frozen | 3837 | 7674 | 78.53 | 43.37 | 56.63 | 140.47 | -12.85 | -16.36 |
| Active Retail Catalog (3,837 SKUs) | 14 | Direct_14D_Tweedie | 3837 | 80577 | 77.56 | 48.31 | 51.69 | 133.98 | -9.22 | -11.89 |
| Active Retail Catalog (3,837 SKUs) | 28 | RolledUp_from_Direct_7D | 3837 | 3837 | 157.06 | 32.41 | 67.59 | 244.16 | -22.52 | -14.34 |
| Active Retail Catalog (3,837 SKUs) | 28 | RolledUp_from_v3_Raw_Frozen | 3837 | 3837 | 157.06 | 32.98 | 67.02 | 248.07 | -25.7 | -16.36 |
| Active Retail Catalog (3,837 SKUs) | 28 | Direct_28D_Tweedie | 3837 | 26859 | 157.58 | 43.73 | 56.27 | 255.24 | -27.67 | -17.56 |
| Top 50 Canonical SKUs | 1 | v3_XGB_Pooled_Daily | 50 | 9800 | 64.52 | 71.19 | 28.81 | 93.69 | -17.66 | -27.37 |
| Top 50 Canonical SKUs | 7 | v3_Direct_7D_Raw_Frozen | 50 | 1400 | 451.63 | 43.57 | 56.43 | 314.67 | -83.37 | -18.46 |
| Top 50 Canonical SKUs | 7 | Direct_7D_Tweedie | 50 | 1400 | 451.63 | 44.29 | 55.71 | 325.07 | -88.37 | -19.57 |
| Top 50 Canonical SKUs | 14 | RolledUp_from_Direct_7D | 50 | 100 | 919.54 | 38.59 | 61.41 | 640.77 | -260.34 | -28.31 |
| Top 50 Canonical SKUs | 14 | RolledUp_from_v3_Raw_Frozen | 50 | 100 | 919.54 | 39.11 | 60.89 | 645.71 | -264.25 | -28.74 |
| Top 50 Canonical SKUs | 14 | Direct_14D_Tweedie | 50 | 1050 | 893.64 | 40.47 | 59.53 | 607.23 | -205.27 | -22.97 |
| Top 50 Canonical SKUs | 28 | RolledUp_from_Direct_7D | 50 | 50 | 1839.08 | 32.78 | 67.22 | 1186.22 | -520.69 | -28.31 |
| Top 50 Canonical SKUs | 28 | RolledUp_from_v3_Raw_Frozen | 50 | 50 | 1839.08 | 33.57 | 66.43 | 1194.22 | -528.51 | -28.74 |
| Top 50 Canonical SKUs | 28 | Direct_28D_Tweedie | 50 | 350 | 1806.54 | 39.13 | 60.87 | 1214.34 | -525.97 | -29.12 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 1 | v3_XGB_Pooled_Daily | 14 | 2744 | 64.41 | 60.87 | 39.13 | 73.74 | -12.82 | -19.9 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 7 | Direct_7D_Tweedie | 14 | 392 | 450.84 | 30.59 | 69.41 | 204.13 | -52.56 | -11.66 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 7 | v3_Direct_7D_Raw_Frozen | 14 | 392 | 450.84 | 31.89 | 68.11 | 203.11 | -42.06 | -9.33 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 14 | RolledUp_from_Direct_7D | 14 | 28 | 922.43 | 28.65 | 71.35 | 396.24 | -197.63 | -21.43 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 14 | Direct_14D_Tweedie | 14 | 294 | 886.13 | 29.0 | 71.0 | 357.48 | -139.87 | -15.78 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 14 | RolledUp_from_v3_Raw_Frozen | 14 | 28 | 922.43 | 30.65 | 69.35 | 414.0 | -206.24 | -22.36 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 28 | RolledUp_from_Direct_7D | 14 | 14 | 1844.86 | 25.39 | 74.61 | 697.51 | -395.27 | -21.43 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 28 | RolledUp_from_v3_Raw_Frozen | 14 | 14 | 1844.86 | 27.23 | 72.77 | 723.67 | -412.47 | -22.36 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 28 | Direct_28D_Tweedie | 14 | 98 | 1803.38 | 31.92 | 68.08 | 752.49 | -403.85 | -22.39 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 1 | v3_XGB_Pooled_Daily | 30 | 5880 | 61.3 | 77.27 | 22.73 | 98.09 | -16.32 | -26.63 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 7 | v3_Direct_7D_Raw_Frozen | 30 | 840 | 429.11 | 49.43 | 50.57 | 338.21 | -83.83 | -19.54 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 7 | Direct_7D_Tweedie | 30 | 840 | 429.11 | 50.33 | 49.67 | 343.6 | -80.74 | -18.82 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 14 | Direct_14D_Tweedie | 30 | 630 | 845.81 | 44.38 | 55.62 | 624.07 | -178.48 | -21.1 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 28 | Direct_28D_Tweedie | 30 | 210 | 1716.43 | 39.67 | 60.33 | 1219.48 | -477.89 | -27.84 |
| Top 50 — Nhóm AZ (CV > 1.00) | 1 | v3_XGB_Pooled_Daily | 6 | 1176 | 80.87 | 67.34 | 32.66 | 111.18 | -35.66 | -44.09 |
| Top 50 — Nhóm AZ (CV > 1.00) | 7 | v3_Direct_7D_Raw_Frozen | 6 | 168 | 566.11 | 43.08 | 56.92 | 396.21 | -177.44 | -31.34 |
| Top 50 — Nhóm AZ (CV > 1.00) | 7 | Direct_7D_Tweedie | 6 | 168 | 566.11 | 46.85 | 53.15 | 439.4 | -210.08 | -37.11 |
| Top 50 — Nhóm AZ (CV > 1.00) | 14 | Direct_14D_Tweedie | 6 | 126 | 1150.32 | 46.69 | 53.31 | 909.56 | -491.82 | -42.75 |
| Top 50 — Nhóm AZ (CV > 1.00) | 28 | Direct_28D_Tweedie | 6 | 42 | 2264.45 | 50.5 | 49.5 | 1879.28 | -1051.38 | -46.43 |
| Top 50 — Top-15 Ổn định nhất | 1 | v3_XGB_Pooled_Daily | 15 | 2940 | 66.23 | 62.78 | 37.22 | 86.65 | -13.0 | -19.63 |
| Top 50 — Top-15 Ổn định nhất | 7 | Direct_7D_Tweedie | 15 | 420 | 463.6 | 33.31 | 66.69 | 244.38 | -53.3 | -11.5 |
| Top 50 — Top-15 Ổn định nhất | 7 | v3_Direct_7D_Raw_Frozen | 15 | 420 | 463.6 | 34.21 | 65.79 | 241.94 | -44.67 | -9.64 |
| Top 50 — Top-15 Ổn định nhất | 14 | Direct_14D_Tweedie | 15 | 315 | 903.17 | 31.13 | 68.87 | 393.57 | -128.74 | -14.25 |
| Top 50 — Top-15 Ổn định nhất | 28 | Direct_28D_Tweedie | 15 | 105 | 1854.38 | 31.88 | 68.12 | 758.38 | -406.32 | -21.91 |
