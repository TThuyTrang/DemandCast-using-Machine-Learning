# SKU Accuracy Frontier (v3 Retail Core): 7D vs. 14D vs. 28D & Phân tầng Ổn định AX

- **Top 50 Canonical SKUs (Direct):** Daily = `38.42%` $ightarrow$ 7D = `65.45%` $ightarrow$ 14D = `67.54%` $ightarrow$ 28D = `56.07%`.
- **Top 50 — Nhóm AX (3 SKUs, $CV \le 0.50$ trên Train):** Daily = `62.27%` $ightarrow$ 7D = `84.63%` $ightarrow$ 14D = `85.55%` $ightarrow$ 28D = `66.94%`.
- **Active Retail Catalog (959 SKUs):** Daily = `30.07%` $ightarrow$ 7D = `61.61%` $ightarrow$ 14D = `63.86%` $ightarrow$ 28D = `56.30%`.

## Bảng Tổng Hợp Đầy Đủ (`sku_accuracy_frontier_summary.csv`)
| granularity | horizon_days | method | n_skus | n_windows | mean_actual | wape_pct | accuracy_pct | rmse | mean_bias_units | relative_bias_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Active Retail Catalog (959 SKUs) | 1 | v3_XGB_Tweedie_Daily | 959 | 187964 | 20.27 | 69.93 | 30.07 | 34.72 | -3.31 | -16.34 |
| Active Retail Catalog (959 SKUs) | 7 | Direct_7D_Tweedie | 959 | 26852 | 141.92 | 38.39 | 61.61 | 117.64 | -13.52 | -9.52 |
| Active Retail Catalog (959 SKUs) | 14 | RolledUp_from_Direct_7D | 959 | 1918 | 262.91 | 29.69 | 70.31 | 175.65 | -25.33 | -9.63 |
| Active Retail Catalog (959 SKUs) | 14 | Direct_14D_Tweedie | 959 | 20139 | 281.8 | 36.14 | 63.86 | 215.67 | -57.68 | -20.47 |
| Active Retail Catalog (959 SKUs) | 28 | RolledUp_from_Direct_7D | 959 | 959 | 525.81 | 20.9 | 79.1 | 280.25 | -50.65 | -9.63 |
| Active Retail Catalog (959 SKUs) | 28 | Direct_28D_Tweedie | 959 | 6713 | 567.67 | 43.7 | 56.3 | 528.86 | -193.39 | -34.07 |
| Top 50 Canonical SKUs | 1 | v3_XGB_Tweedie_Daily | 50 | 9800 | 105.32 | 61.58 | 38.42 | 115.01 | -22.37 | -21.24 |
| Top 50 Canonical SKUs | 7 | Direct_7D_Tweedie | 50 | 1400 | 737.21 | 34.55 | 65.45 | 391.19 | -117.7 | -15.97 |
| Top 50 Canonical SKUs | 14 | RolledUp_from_Direct_7D | 50 | 100 | 1379.73 | 28.69 | 71.31 | 608.21 | -219.71 | -15.92 |
| Top 50 Canonical SKUs | 14 | Direct_14D_Tweedie | 50 | 1050 | 1460.85 | 32.46 | 67.54 | 706.92 | -335.31 | -22.95 |
| Top 50 Canonical SKUs | 28 | RolledUp_from_Direct_7D | 50 | 50 | 2759.46 | 21.19 | 78.81 | 1021.1 | -439.42 | -15.92 |
| Top 50 Canonical SKUs | 28 | Direct_28D_Tweedie | 50 | 350 | 2948.84 | 43.93 | 56.07 | 1776.85 | -1217.17 | -41.28 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 1 | v3_XGB_Tweedie_Daily | 3 | 588 | 114.41 | 37.73 | 62.27 | 76.41 | -8.29 | -7.25 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 7 | Direct_7D_Tweedie | 3 | 84 | 800.87 | 15.37 | 84.63 | 166.83 | -42.18 | -5.27 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 14 | Direct_14D_Tweedie | 3 | 63 | 1588.1 | 14.45 | 85.55 | 306.02 | -201.62 | -12.7 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 14 | RolledUp_from_Direct_7D | 3 | 6 | 1592.5 | 14.5 | 85.5 | 284.02 | -142.48 | -8.95 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 28 | RolledUp_from_Direct_7D | 3 | 3 | 3185.0 | 8.95 | 91.05 | 287.42 | -284.97 | -8.95 |
| Top 50 — Nhóm AX (CV ≤ 0.50) | 28 | Direct_28D_Tweedie | 3 | 21 | 3203.48 | 33.06 | 66.94 | 1178.73 | -1059.13 | -33.06 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 1 | v3_XGB_Tweedie_Daily | 38 | 7448 | 100.45 | 57.95 | 42.05 | 91.22 | -19.13 | -19.05 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 7 | Direct_7D_Tweedie | 38 | 1064 | 703.14 | 31.31 | 68.69 | 328.22 | -101.39 | -14.42 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 14 | Direct_14D_Tweedie | 38 | 798 | 1396.93 | 31.4 | 68.6 | 626.17 | -322.83 | -23.11 |
| Top 50 — Nhóm AY (0.50 < CV ≤ 1.00) | 28 | Direct_28D_Tweedie | 38 | 266 | 2812.55 | 41.83 | 58.17 | 1610.67 | -1139.66 | -40.52 |
| Top 50 — Nhóm AZ (CV > 1.00) | 1 | v3_XGB_Tweedie_Daily | 9 | 1764 | 122.84 | 81.48 | 18.52 | 190.82 | -40.75 | -33.18 |
| Top 50 — Nhóm AZ (CV > 1.00) | 7 | Direct_7D_Tweedie | 9 | 252 | 859.85 | 51.68 | 48.32 | 621.3 | -211.75 | -24.63 |
| Top 50 — Nhóm AZ (CV > 1.00) | 14 | Direct_14D_Tweedie | 9 | 189 | 1688.3 | 41.82 | 58.18 | 1043.82 | -432.53 | -25.62 |
| Top 50 — Nhóm AZ (CV > 1.00) | 28 | Direct_28D_Tweedie | 9 | 63 | 3439.4 | 54.55 | 45.45 | 2474.52 | -1597.08 | -46.44 |
| Top 50 — Top-15 Ổn định nhất | 1 | v3_XGB_Tweedie_Daily | 15 | 2940 | 91.83 | 52.5 | 47.5 | 75.21 | -7.08 | -7.71 |
| Top 50 — Top-15 Ổn định nhất | 7 | Direct_7D_Tweedie | 15 | 420 | 642.82 | 24.98 | 75.02 | 216.55 | -27.35 | -4.25 |
| Top 50 — Top-15 Ổn định nhất | 14 | Direct_14D_Tweedie | 15 | 315 | 1265.91 | 23.52 | 76.48 | 380.74 | -161.45 | -12.75 |
| Top 50 — Top-15 Ổn định nhất | 28 | Direct_28D_Tweedie | 15 | 105 | 2571.29 | 34.15 | 65.85 | 1108.03 | -834.96 | -32.47 |
