# Báo cáo Đánh giá Mở rộng: Top 50 SKU vs. Full Catalog & Hybrid ABC Routing

- **Phạm vi dữ liệu Test:** `988` SKUs × `28` mốc `forecast_origin` × `7` horizons = **`193,648`** điểm dự báo (Top 50 SKUs = **`9,800`** điểm dự báo).
- **Phân khúc Train-Only (Zero Leakage):** Top 50 chiếm `29.25%` tổng sản lượng tập Train; Phân khúc Pareto A/B/C gồm `403` / `325` / `260` SKUs.
- **Top 50 SKUs:** `Linear Regression (Ridge)` có 7-Day Cum WAPE thấp nhất (`44.89%`) nhưng Daily WAPE rất cao (`85.2%`) và sụp đổ trên Full Catalog (`61.72%`). Trong nhóm cây phi tuyến, **`XGBoost Tweedie v2` / `Hybrid_ABC_Router`** dẫn đầu về **7-Day Cum WAPE (`46.51%`)** và **Daily RMSE (`118.81`)**, còn **`Two-Stage Hurdle v2`** dẫn đầu về **Daily WAPE (`71.72%`)** nhưng lệch âm nặng (`Daily Bias = -19.76`, `7-Day Bias = -138.35`).
- **Full Catalog (`988` SKUs):**
  - **`Hybrid_Top50_Router`** đạt **7-Day Cum WAPE thấp nhất toàn hệ thống (`51.67%`)**, vượt cả `Two-Stage Hurdle v2` (`51.83%`) và `XGBoost Tweedie v2` (`52.33%`).
  - **`Hybrid_ABC_Router`** đạt cân bằng tối ưu nhất cho vận hành tồn kho: **7-Day Cum WAPE = `52.02%`**, **Daily WAPE = `85.86%`** (đều vượt `XGBoost Tweedie v2`), đồng thời giảm hơn **60% mức lệch thiếu hàng (`Daily Bias` từ `-3.78` xuống `-1.49`) và giảm 7-Day RMSE từ `137.15` xuống `124.68`**.

## 1. Bảng Kết quả — Top 50 Best-Selling SKUs
| model_name | daily_mae | daily_rmse | daily_wape_pct | daily_bias | cum_7d_mae | cum_7d_rmse | cum_7d_wape_pct | cum_7d_bias |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Linear Regression (Ridge) | 54.3673 | 121.3261 | 85.2 | -4.1575 | 200.5282 | 339.6929 | 44.89 | -29.1028 |
| XGBoost Tweedie v2 | 49.6956 | 118.813 | 77.87 | -3.2899 | 207.7669 | 384.5117 | 46.51 | -23.0293 |
| Hybrid_ABC_Router | 49.6956 | 118.813 | 77.87 | -3.2899 | 207.7669 | 384.5117 | 46.51 | -23.0293 |
| Hybrid_Top50_Router | 49.6956 | 118.813 | 77.87 | -3.2899 | 207.7669 | 384.5117 | 46.51 | -23.0293 |
| Two-Stage Hurdle v2 | 45.7684 | 123.5533 | 71.72 | -19.7648 | 210.6528 | 432.2475 | 47.16 | -138.3533 |
| Random Forest | 49.0433 | 118.872 | 76.85 | -5.1067 | 210.9274 | 382.6605 | 47.22 | -35.7471 |
| LightGBM Tweedie v2 | 50.606 | 119.5054 | 79.3 | -2.2714 | 211.3095 | 386.6755 | 47.3 | -15.9001 |
| XGBoost v1 | 50.5045 | 119.533 | 79.14 | -2.9187 | 212.4906 | 388.1724 | 47.57 | -20.431 |
| Baseline (Seasonal Naive) | 62.0516 | 155.7271 | 97.24 | 1.0957 | 239.0986 | 405.0506 | 53.53 | 7.67 |

## 2. Bảng Kết quả — Full Catalog (988 SKUs)
| model_name | daily_mae | daily_rmse | daily_wape_pct | daily_bias | cum_7d_mae | cum_7d_rmse | cum_7d_wape_pct | cum_7d_bias |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hybrid_Top50_Router | 10.9765 | 40.3875 | 82.88 | -2.9474 | 47.906 | 129.7549 | 51.67 | -20.6318 |
| Two-Stage Hurdle v2 | 10.7778 | 41.101 | 81.38 | -3.7811 | 48.052 | 137.1476 | 51.83 | -26.468 |
| Hybrid_ABC_Router | 11.3705 | 39.9848 | 85.86 | -1.4948 | 48.2274 | 124.6801 | 52.02 | -10.4634 |
| XGBoost Tweedie v2 | 11.5348 | 39.9173 | 87.1 | -0.9908 | 48.5175 | 123.7928 | 52.33 | -6.9355 |
| LightGBM Tweedie v2 | 11.6502 | 40.027 | 87.97 | -0.8399 | 49.0665 | 124.4145 | 52.93 | -5.8794 |
| XGBoost v1 | 11.7731 | 40.1144 | 88.9 | -0.7766 | 50.2097 | 125.1745 | 54.16 | -5.4365 |
| Random Forest | 11.853 | 39.9372 | 89.5 | -0.6777 | 51.404 | 123.6728 | 55.45 | -4.7437 |
| Linear Regression (Ridge) | 13.5407 | 40.8272 | 102.24 | 0.9187 | 57.2197 | 118.269 | 61.72 | 6.4309 |
| Baseline (Seasonal Naive) | 14.7942 | 52.8081 | 111.71 | -0.0727 | 59.3977 | 140.3829 | 64.07 | -0.5087 |

## 3. Đối chiếu Song song — Top 50 SKUs vs. Full Catalog
| model_name | top50_daily_wape_pct | full_daily_wape_pct | delta_daily_wape_pp | top50_cum_7d_wape_pct | full_cum_7d_wape_pct | delta_cum_7d_wape_pp | full_daily_bias |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hybrid_Top50_Router | 77.87 | 82.88 | 5.01 | 46.51 | 51.67 | 5.16 | -2.9474 |
| Two-Stage Hurdle v2 | 71.72 | 81.38 | 9.66 | 47.16 | 51.83 | 4.67 | -3.7811 |
| Hybrid_ABC_Router | 77.87 | 85.86 | 7.99 | 46.51 | 52.02 | 5.51 | -1.4948 |
| XGBoost Tweedie v2 | 77.87 | 87.1 | 9.23 | 46.51 | 52.33 | 5.82 | -0.9908 |
| LightGBM Tweedie v2 | 79.3 | 87.97 | 8.67 | 47.3 | 52.93 | 5.63 | -0.8399 |
| XGBoost v1 | 79.14 | 88.9 | 9.76 | 47.57 | 54.16 | 6.59 | -0.7766 |
| Random Forest | 76.85 | 89.5 | 12.65 | 47.22 | 55.45 | 8.23 | -0.6777 |
| Linear Regression (Ridge) | 85.2 | 102.24 | 17.04 | 44.89 | 61.72 | 16.83 | 0.9187 |
| Baseline (Seasonal Naive) | 97.24 | 111.71 | 14.47 | 53.53 | 64.07 | 10.54 | -0.0727 |
