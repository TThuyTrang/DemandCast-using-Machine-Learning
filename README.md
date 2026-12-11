# DemandCast (`v3.0_clean`) × RetailIQ

> **Hệ thống Dự báo Nhu cầu Bán lẻ Đa mã hàng (*Intermittent Retail Demand Forecasting*) & Tối ưu Hóa Tồn kho Bất đối xứng Theo Mùa (*Seasonal Asymmetric ML ROP*) — Tích hợp Trọn vẹn từ Pipeline Medallion đến Ứng dụng Web Flask.**

![Python](https://img.shields.io/badge/Python-3.12%2B%20(pinned%203.13)-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/Package%20Manager-uv-DE5FE9)
![Schema](https://img.shields.io/badge/Data%20Contract-v3.0__clean%20(SHA--256%20Locked)-00A896)
![Champion](https://img.shields.io/badge/Champion%20Model-v3__Direct__7D__Raw%20(XGBoost%20Tweedie)-FF6F00)
![Tests](https://img.shields.io/badge/Web%20Tests-48%20Passed%20(pytest)-2EA44F)

---

## 1. Tổng quan bài toán & Giá trị cốt lõi

Trong bán lẻ đa mã hàng (*multi-SKU retail*) như tập dữ liệu thực tế **UCI Online Retail II** (`1,067,371` dòng giao dịch thô, `4,714` mã hàng, `2` năm hoạt động `2009-12-01` → `2011-12-09`), nhu cầu ở cấp SKU đơn lẻ mang đặc trưng **thưa, lệch phải mạnh (*intermittent & right-skewed*), nhiễu từ đơn sỉ B2B đột biến và biến động mùa vụ Q4/Giáng sinh rất gắt**. Nếu huấn luyện máy học trực tiếp trên dữ liệu thô hoặc áp dụng quy tắc điểm đặt hàng lại tĩnh (*Static Naive ROP*), doanh nghiệp đồng thời đối mặt hai tổn thất lớn:

1. **Cháy hàng (*Stock-out*) ở nhóm sản phẩm lõi (Nhóm A):** Gây thất thoát doanh thu nghiêm trọng trong giai đoạn cao điểm tháng 11–12.
2. **Tồn kho ứ đọng cuối mùa (*Post-Peak Overstock*):** Giam vốn lưu động ở nhóm đuôi dài (Nhóm B/C) sau cao điểm mua sắm.

**DemandCast (`v3.0_clean`) × RetailIQ** giải quyết bài toán theo chuỗi khép kín **End-to-End**:
- **Chuẩn hóa dữ liệu Medallion (`Bronze → Silver v2.0_flagged → Gold v3.0_clean`):** Bóc tách cửa sổ chồng lặp, lọc giao dịch hoàn/huỷ/phí, khóa ngưỡng B2B & ngoại lai hoàn toàn trên tập Train, xây dựng đúng **48 đặc trưng điểm-thời-gian (`FEATURE_COLS`)** không rò rỉ dữ liệu và khóa toàn vẹn bằng **SHA-256**.
- **Mô hình dự báo vô địch & Kiểm chứng khoa học (`NB04 → NB12`):** Đối chuẩn đa mô hình (`Seasonal Naive`, `Ridge`, `Random Forest`, `XGBoost Tweedie`, `Global LightGBM`, `Global CatBoost`), phân tích biên độ chính xác đa chân trời (`1D → 7D → 14D → 28D`), kiểm toán độ lệch (*Bias Audit & v4 Calibration*) và kiểm chứng dữ liệu ngoại sinh (`UK Calendar`, `Google Trends`, `GBP/EUR FX`, `UK Weather`).
- **Tối ưu tồn kho bất đối xứng (`NB13`):** Chuyển hóa dự báo `v3_Direct_7D_Raw` thành chính sách **Seasonal Asymmetric ML ROP** với cơ chế bổ sung giữa kỳ (*Mid-Cycle Top-up*) cho nhóm A và siết tồn kho cuối mùa (*End-of-Season Taper*) cho nhóm B/C.
- **Ứng dụng Web RetailIQ (`web/`):** Kết nối **chỉ đọc (Read-Only)** trực tiếp tới `data/3_gold/`, `configs/`, `reports/` ở thư mục gốc, phục vụ suy luận trực tiếp bằng `v3_direct_7d_best.json`, hiển thị động 13 biểu đồ PNG nghiên cứu qua `/report-figures/...`, và hỗ trợ vận hành sổ cái tồn kho giao dịch trên MySQL.

---

## 2. Kết quả định lượng nổi bật (Blind Test 28 ngày: `2011-11-05` → `2011-12-02`)

### 2.1. Hiệu quả tối ưu vận hành tồn kho (`NB13` — Mô phỏng 4 chu kỳ đặt hàng trên toàn kho)

> Nguồn đối chiếu: `reports/v3_clean_benchmark/inventory/inventory_overall_comparison.csv` & `inventory_policy_by_abc_xyz.csv`.

| Phạm vi đánh giá | Chính sách tồn kho | Số SKU | Fill Rate (%) | CSL đạt được (%) | Thiệt hại cháy hàng (£) | Tồn kho cuối mùa Post-Peak (£) | Mid-Cycle Top-ups |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Active Retail Catalog** *(602,657 đv)* | Static Naive ROP | 3,837 | 78.20% | 89.95% | £244,736 | £490,439 | 0 |
| **Active Retail Catalog** *(602,657 đv)* | Dynamic ML ROP Base (`v3_Direct_7D_Raw`) | 3,837 | 89.44% | 93.20% | £119,905 | £398,295 | 0 |
| **Active Retail Catalog** *(602,657 đv)* | **Seasonal Asymmetric ML ROP (Champion)** | **3,837** | **90.40%** *(+12.20 pp vs Naive)* | **90.66%** | **£96,122** *(-60.7% vs Naive)* | **£385,249 (£385.2K)** *(-£105.2K vs Naive)* | **337** |
| **Group A Core (AX/AY/AZ)** *(400,454 đv)* | Static Naive ROP | 984 | 83.28% | 90.42% | £155,492 | £340,451 | 0 |
| **Group A Core (AX/AY/AZ)** *(400,454 đv)* | Dynamic ML ROP Base (`v3_Direct_7D_Raw`) | 984 | 90.22% | 91.39% | £87,340 | £258,249 | 0 |
| **Group A Core (AX/AY/AZ)** *(400,454 đv)* | **Seasonal Asymmetric ML ROP (Champion)** | **984** | **94.66%** | **94.49%** | **£45,557** **(-47.8% vs ML Base · -70.7% vs Naive)** | **£304,432** | **337** |
| **Top 50 Canonical SKUs** *(91,954 đv)* | Static Naive ROP | 50 | 88.35% | 87.50% | £18,418 | £30,664 | 0 |
| **Top 50 Canonical SKUs** *(91,954 đv)* | Dynamic ML ROP Base (`v3_Direct_7D_Raw`) | 50 | 90.59% | 85.00% | £13,700 | £23,710 | 0 |
| **Top 50 Canonical SKUs** *(91,954 đv)* | **Seasonal Asymmetric ML ROP (Champion)** | **50** | **96.09%** | **89.50%** | **£4,045** *(-70.5% vs ML Base · -78.0% vs Naive)* | **£27,500** | **30** |

- **Điểm nhấn nghiệp vụ:** Chính sách **Seasonal Asymmetric ML ROP** nâng **Fill Rate toàn kho lên `90.40%`** (`+12.20 pp` so với Naive), bảo vệ **Nhóm A đạt `94.66%`**, cắt giảm **`-47.8%` thiệt hại doanh thu cháy hàng Nhóm A** so với ML Base (và **`-60.7%` toàn kho**, tiết kiệm **`£148,614`** chỉ trong 28 ngày so với Naive), đồng thời giữ giá trị tồn kho cuối mùa ở mức **`£385.2K`** (thấp hơn `£105.2K` so với Naive và thấp hơn `£13.0K` so với ML Base).

### 2.2. Độ chính xác dự báo đa cấp độ (`v3_Direct_7D_Raw` — 4-Tier Accuracy Ladder + Class A)

> Nguồn đối chiếu: `reports/v3_clean_benchmark/v3_production/v3_4tier_accuracy_ladder.csv` & `reports/v4_calibration_experiment/audit_v3_consistency.md`.

| Cấp độ đánh giá (Granularity) | Số nhóm | Số cửa sổ 7D | Accuracy 7D (`1 - WAPE`) | WAPE (%) | MAE | RMSE | Relative Bias (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **4. Bottom-Up Total Store 7D** | 1 | 28 | **85.91%** | 14.09% | 21,296.43 | 26,701.18 | -12.25% |
| **3. 3-digit Product Line** | 114 | 3,192 | **77.10%** | 22.90% | 303.61 | 693.20 | -12.25% |
| **1. Top 50 Canonical SKUs** | 50 | 1,400 | **56.43%** | 43.57% | 196.79 | 314.67 | -18.46% |
| **Class A Active Retail** *(chiếm 65.86% SL)* | 984 | 27,552 | **50.39%** | 49.61% | 50.19 | 132.34 | -15.29% |
| **2. Full Active Retail Catalog** | 3,837 | 107,436 | **44.78%** | 55.22% | 21.76 | 75.18 | -12.25% |

### 2.3. Đối chuẩn mô hình (`NB04 → NB07`) & Phát hiện khoa học (`NB09 → NB12`)

> Nguồn đối chiếu: `reports/v3_clean_benchmark/comparison/model_comparison_summary.csv`.

| Mô hình (Benchmark `v3.0_clean`) | Top 50 Acc / WAPE | Active Catalog (3,837 SKUs) Acc / WAPE | Bottom-Up Total Store 7D Acc / WAPE | Total Store Rel. Bias |
| :--- | :---: | :---: | :---: | :---: |
| `Seasonal_Naive_7D` | 56.55% / 43.45% | 42.37% / 57.63% | 83.73% / 16.27% | -16.22% |
| `Ridge_Regression_7D` | 57.82% / 42.18% | 44.86% / 55.14% | 76.48% / 23.52% | -23.52% |
| `Random_Forest_7D` | 58.17% / 41.83% | 45.00% / 55.00% | 81.71% / 18.29% | -17.64% |
| `XGB_Tweedie_7D_Clean` *(target capped)* | 54.74% / 45.26% | 45.21% / 54.79% | 76.24% / 23.76% | -23.76% |
| `XGB_Tweedie_7D_Raw` *(target raw)* | 56.66% / 43.34% | 44.74% / 55.26% | **86.40% / 13.60%** | **-11.89%** |
| **`v3_Direct_7D_Raw` (Production Champion)** | **56.43% / 43.57%** | **44.78% / 55.22%** | **85.91% / 14.09%** | **-12.25%** |

**Tổng hợp 4 kiểm chứng khoa học (`NB09 → NB12`):**
- **NB09 — Global LightGBM vs. Global CatBoost:** Khi bổ sung 5 biến phân loại toàn cục (`sku_id`, `product_family_id`, `product_line_id`, `department_id`, `abc_xyz_id`), `Global_CatBoost_Tweedie (Val-Stop)` đẩy độ chính xác Total Store lên **`90.43%`** (WAPE `9.57%`, Bias `-1.41%`) và `CatBoost (Refit)` đạt **`58.67%`** Top 50 / **`78.75%`** Product Line; ngược lại `Global_LightGBM_Tweedie` tụt hậu (`52.70%` Top 50, `81.14%` Total Store).
- **NB10 — Kiểm toán đồng nhất & Hiệu chuẩn v4 Post-Hoc Calibration:** Xác minh khớp 100% chéo giữa `NB08` và `NB09` (`max diff = 0.000000`). Chứng minh hệ số hiệu chuẩn học trên tập Validation tháng 10 làm giảm Total Store Accuracy trong cao điểm tháng 11 (`85.91%` → `81.51%` Global / `81.18%` ABC), khẳng định dịch chuyển mùa vụ Q4 cần được xử lý bất đối xứng ở tầng tồn kho (`NB13`).
- **NB11 — Đường biên độ chính xác SKU (`1D → 7D → 14D → 28D`) & Ổn định AX/AY/AZ:** Top 50 Canonical gồm **`AX: 14` · `AY: 30` · `AZ: 6` SKUs**. Khi gom chu kỳ sang 14D/28D (Rolled-Up từ Direct 7D), độ chính xác Active Catalog tăng từ `10.14%` (1D) → `44.78%` (7D) → `56.91%` (14D) → **`67.59%`** (28D); riêng **Top 50 Nhóm AX** tăng từ `39.13%` (1D) → `69.41%` (7D) → `71.35%` (14D) → **`74.61%`** (28D).
- **NB12 — Dữ liệu ngoại sinh & Drop-One Ablation:** Xây dựng riêng `external_medallion/` (4 nhóm `G1` UK B2B Calendar, `G2` Google Trends `114×791`, `G3` GBP/EUR FX, `G4` UK Weather; độ trễ chống rò rỉ `>= 7` ngày, `0` backward-fill). Cấu hình `v3 + G1 + G2` đạt **`87.83%`** Total Store (`-1.24 pp` WAPE) và **`78.18%`** Product Line (`-0.64 pp`); phân tích Drop-One cho thấy **`G1` UK B2B Calendar** mang lại giá trị biên lớn nhất (`-1.63 pp` Total Store, `-1.13 pp` Top 50), trong khi `G4` Weather hơi làm giảm hiệu năng trên Top 50 (`+0.04 pp`).

---

## 3. Sơ đồ kiến trúc End-to-End

```text
+---------------------------------------------------------------------------------------------------+
|                             DEMANDCAST (v3.0_clean) x RETAILIQ ARCHITECTURE                       |
|                              Managed by uv (pyproject.toml + uv.lock)                             |
+---------------------------------------------------------------------------------------------------+

 [1. RAW SOURCE]
   data/raw/online_retail_II.xlsx  (1,067,371 rows | 2009-12-01 -> 2011-12-09)
          |
          v
 [2. MEDALLION DATA PIPELINE (NB01 -> NB03)]
   +--> 1_bronze/  : sheet_2009_2010_raw.parquet + sheet_2010_2011_raw.parquet
   +--> 2_silver/  : v2.0_flagged (991,989 sales rows | 4,715 dim_product SKUs | silver_dq_log.json)
   |                 [Dedup overlap 22,523 + full-row 11,812 | Train-only B2B thresholds locked]
   +--> 3_gold/    : v3.0_clean   (2,923,842 SKU-day rows x 82 cols | 48 point-in-time FEATURE_COLS)
                     [Mass balance: 10,232,858 units | Locked SHA-256 in gold_metadata.json]
                     [Immutable configs in configs/silver_b2b_thresholds.json & gold_feature_thresholds.json]
          |
          +--------------------------------------------------+
          | (Strictly Read-Only Data Contract)               |
          v                                                  v
 [3. MODELING & SCIENTIFIC VERIFICATION (NB04 -> NB12)]   [4. INVENTORY OPTIMIZATION (NB13)]
   |-- NB04-NB07: Benchmark (Naive, Ridge, RF, XGB)          |-- 4-cycle 28D simulation (3,837 SKUs)
   |-- NB08     : Champion v3_Direct_7D_Raw                  |-- Asymmetric Service Levels (AX..CZ)
   |              -> v3_direct_7d_best.json (161 trees)      |-- Mid-Cycle Top-up (337 events, Group A)
   |-- NB09     : Global LightGBM vs. CatBoost Pilot         |-- End-of-Season Taper (Post-Peak £385.2K)
   |-- NB10     : Bias Audit & v4 Post-Hoc Calibration       +-> reports/v3_clean_benchmark/inventory/
   |-- NB11     : 1D->7D->14D->28D Frontier & AX/AY/AZ
   +-- NB12     : Exogenous Medallion (G1..G4) & Drop-One
          |                                                  |
          +------------------------+-------------------------+
                                   | (Read-Only Parquet / CSV / JSON / PNG)
                                   v
 [5. RETAILIQ WEB APPLICATION (web/ · Flask + Waitress + Chart.js + Optional MySQL)]
   |-- web/forecast_service.py      : Live 7D inference via v3_direct_7d_best.json (48 Gold features)
   |-- web/retailiq/adapter_v3.py   : Direct Read-Only loader from root data/, configs/, reports/
   |-- web/retailiq/routes.py       : 7 Pages (/, /dashboard, /products, /forecast, /inventory,
   |                                  /alerts, /analytics) + REST APIs + /report-figures/<png>
   +-- Optional MySQL (InnoDB)      : Transactional stock ledger, alert settings, persisted forecasts
```

---

## 4. Điểm nhấn kỹ thuật & Quản trị dữ liệu

1. **Giao thức tách thời gian chống rò rỉ (*Leakage-Free Temporal Split + 7D Gap*):**
   - **Train origins:** `<= 2011-09-23` *(ngưỡng cắt train `2011-09-30`)*
   - **Gap Train–Val (7 ngày):** `2011-09-24` → `2011-09-30`
   - **Validation (28 origins):** `2011-10-01` → `2011-10-28`
   - **Gap Val–Test (7 ngày):** `2011-10-29` → `2011-11-04`
   - **Blind Test (28 origins):** `2011-11-05` → `2011-12-02` *(đích 7D kết thúc `2011-12-09`)*
   - Đã vượt qua kiểm định cắt thời gian (*Cutoff Leakage Test*) tại ngày `2011-10-15` trên đủ **48/48 đặc trưng** (`gold_metadata.json`).
2. **Phân tầng `ABC-XYZ` & Ngưỡng B2B chỉ tính trên tập Train:**
   - Ngưỡng lọc B2B (`line_qty_p99 = 120`, `invoice_qty_p99 = 2,222.77`, `extreme_qty = 1,000`, `wash_trade_window = 7D`) và phân vị `p95` cap của `4,571` SKU cùng phân nhóm `ABC` (`<=80%` / `80–95%` / `>95%`) và `XYZ` (`CV <=0.5` / `0.5–1.0` / `>1.0`) đều được tính độc lập trên tập Train và khóa cứng trong `configs/`.
3. **Khóa bất biến dữ liệu gốc bằng SHA-256 (*Read-Only Data Contract*):**
   - Toàn bộ ứng dụng web `web/` và các thí nghiệm `NB09–NB13` truy cập dữ liệu gốc ở chế độ **Read-Only**; mọi lần chạy `uv run pytest web/tests` tự động kiểm tra lại mã băm SHA-256 của dữ liệu Gold:
     - `data/3_gold/gold_sku_daily.parquet`: `94d4503120cf5c55654560925643a7b44655dd6c9bf62856f2290b38112d3d14`
     - `data/3_gold/gold_line_daily.parquet`: `3e312f1a6931991171f22f2089b7704c9f73b5a4706b5f13440dd429c82dabd3`
4. **Điều tiết tồn kho bất đối xứng theo mùa (`NB13`):**
   - **Nâng mức phục vụ Nhóm A (`AX 99.5%`, `AY 99.0%`, `AZ 97.5%`) + Mid-Cycle Top-up:** Kích hoạt `337` đợt bổ sung giữa kỳ cho các mã chủ lực khi nhu cầu thực tăng tốc đột biến trong cao điểm tháng 11–12.
   - **End-of-Season Taper cho Nhóm B/C:** Chủ động hạ mức bảo hộ ở đuôi dài (`CZ 75.8%`, `BZ 87.5%`) để tránh tồn đọng vốn sau đỉnh Giáng sinh (`Post-Peak Inventory = £385.2K`).

---

## 5. Bản đồ chi tiết 13 Notebooks (`NB01 → NB13`) & Thư mục `reports/`

| # | Notebook (`notebooks/`) | Mục tiêu kỹ thuật & nghiệp vụ | Đầu ra chính (`data/` · `configs/` · `reports/`) |
| :-: | :--- | :--- | :--- |
| **01** | `01_bronze_ingestion.ipynb` | Nạp 2 sheet thô Excel `Online Retail II` (`1,067,371` dòng) sang Parquet chuẩn kiểu. | `data/1_bronze/sheet_2009_2010_raw.parquet`, `sheet_2010_2011_raw.parquet` |
| **02** | `02_silver_cleaning.ipynb` | Khử cửa sổ trùng lặp (`22,523`), trùng hoàn toàn (`11,812`), tách trả hàng/phí, gắn cờ B2B & wash-trade (`v2.0_flagged`). | `data/2_silver/*.parquet`, `silver_dq_log.{csv,json}`, `configs/silver_b2b_thresholds.json` |
| **03** | `03_gold_feature_engineering.ipynb` | Tạo lưới SKU-ngày (`2,923,842` dòng), 48 đặc trưng không rò rỉ, ABC-XYZ Train-only, p95 cap và khóa SHA-256 (`v3.0_clean`). | `data/3_gold/gold_sku_daily.parquet`, `gold_line_daily.parquet`, `gold_metadata.json`, `configs/gold_feature_thresholds.json` |
| **04** | `04_train_linear_regression.ipynb` | Huấn luyện & đánh giá chuẩn cơ sở tuyến tính (`Seasonal_Naive_7D`, `Ridge_Regression_7D`). | `reports/v3_clean_benchmark/lr/` (`lr_metrics.csv`, figures) |
| **05** | `05_train_random_forest.ipynb` | Huấn luyện & đánh giá mô hình cây phi tuyến `Random_Forest_7D` trên Active Retail SKUs. | `reports/v3_clean_benchmark/rf/` (`rf_metrics.csv`, figures) |
| **06** | `06_train_xgboost.ipynb` | Huấn luyện `XGB_Tweedie_7D_Raw` vs `XGB_Tweedie_7D_Clean` và phân tích learning curve. | `reports/v3_clean_benchmark/xgb/` (`xgb_metrics.csv`, models, figures) |
| **07** | `07_evaluation_model_comparison.ipynb` | Tổng hợp đối chuẩn 5 mô hình trên Top 50, Active Retail (`3,837`) và Total Store 7D. | `reports/v3_clean_benchmark/comparison/` (`model_comparison_summary.csv`, 3 PNG) |
| **08** | `08_production_v3_direct_and_abc_xyz.ipynb` | Chọn mô hình vô địch `v3_Direct_7D_Raw`, xuất thang đo 4 cấp, ma trận ABC-XYZ và model JSON. | `reports/v3_clean_benchmark/v3_production/` (`v3_direct_7d_best.json`, `v3_4tier_accuracy_ladder.csv`, `v3_abc_xyz_breakdown.csv`, 6 PNG) |
| **09** | `09_ablation_global_lgbm_vs_catboost.ipynb` | Thí nghiệm Global LightGBM vs Global CatBoost với 5 biến Categorical trên 5 lát cắt chuẩn. | `reports/ablation_global_v4_pilot/` (`ablation_global_lgbm_vs_catboost.csv`, `ablation_summary.md`, 2 PNG) |
| **10** | `10_audit_v3_and_v4_calibration.ipynb` | Kiểm toán đồng nhất mẫu số & bias 3 dạng; kiểm chứng v4 Post-Hoc Calibration trên Blind Test. | `reports/v4_calibration_experiment/` (`v4_calibration_comparison.csv`, `audit_v3_consistency.md`, 3 PNG) |
| **11** | `11_sku_accuracy_frontier_14d_28d_ax.ipynb` | Khảo sát biên độ chính xác đa chân trời (`1D → 7D → 14D → 28D`) và phân tầng ổn định `AX/AY/AZ`. | `reports/v3_sku_frontier/` (`sku_accuracy_frontier_summary.csv`, `top50_stability_ax_ay_az.csv`, 1 PNG) |
| **12** | `12_exogenous_features_and_ablation.ipynb` | Xây dựng Medallion ngoại sinh độc lập (`G1..G4`) và kiểm chứng Drop-One Marginal Impact. | `reports/v3_exogenous_ablation/` (`exogenous_ablation_results.csv`, `exogenous_drop_one_summary.csv`, `external_medallion/`, 2 PNG) |
| **13** | `13_inventory_safety_stock_rop.ipynb` | Mô phỏng tồn kho 28 ngày: Static Naive vs Dynamic ML Base vs Seasonal Asymmetric ML ROP & Top-50 ROP. | `reports/v3_clean_benchmark/inventory/` (`inventory_overall_comparison.csv`, `inventory_policy_by_abc_xyz.csv`, `sku_rop_recommendations_top50.csv`, 3 PNG) |

---

## 6. Cấu trúc thư mục dự án

```text
DemandCast/
├── pyproject.toml                       # Cấu hình gói dự án, dependencies runtime/dev & pytest (uv)
├── uv.lock                              # Khóa phiên bản thư viện nhất quán toàn dự án
├── .python-version                      # Python 3.13
├── .gitignore                           # Chặn dữ liệu nhị phân nặng (*.xlsx, *.parquet, *.joblib, .venv)
├── README.md                            # Tài liệu tổng quan dự án (tệp này)
├── configs/                             # Ngưỡng Train-only đã khóa bất biến
│   ├── silver_b2b_thresholds.json
│   └── gold_feature_thresholds.json
├── data/                                # Tầng dữ liệu Medallion (Parquet cục bộ, chỉ giữ log/metadata trên Git)
│   ├── raw/                             # online_retail_II.xlsx (ignored)
│   ├── 1_bronze/                        # Parquet thô theo sheet (ignored)
│   ├── 2_silver/                        # silver_dq_log.{csv,json} + Parquet Silver (v2.0_flagged)
│   └── 3_gold/                          # gold_metadata.json (khóa SHA-256) + Parquet Gold (v3.0_clean)
├── notebooks/                           # 13 Jupyter Notebooks chuẩn hóa (01 -> 13)
├── reports/                             # Báo cáo CSV, Markdown, Model JSON & 13+ biểu đồ PNG
│   ├── v3_clean_benchmark/              # comparison/, lr/, rf/, xgb/, v3_production/, inventory/
│   ├── ablation_global_v4_pilot/        # Kết quả NB09
│   ├── v4_calibration_experiment/       # Kết quả NB10
│   ├── v3_sku_frontier/                 # Kết quả NB11
│   └── v3_exogenous_ablation/           # Kết quả NB12 + external_medallion/
├── src/demandcast/                      # Gói Python lõi dự án (data, features, models, inventory, agents, viz)
├── tests/                               # Unit tests lõi dự án
└── web/                                 # Ứng dụng Web RetailIQ tích hợp Read-Only vào gốc DemandCast
    ├── app.py                           # Entry point WSGI Waitress (`uv run python web/app.py`)
    ├── forecast_service.py              # Suy luận trực tiếp 7D từ v3_direct_7d_best.json (48 Gold features)
    ├── .env.example                     # Mẫu cấu hình kết nối MySQL (tùy chọn)
    ├── database/                        # Backup SQL schema mẫu (InnoDB)
    ├── retailiq/                        # Flask package: __init__.py, adapter_v3.py, services.py, routes.py,
    │   │                                # models.py, cli.py, resources/, static/, templates/
    ├── scripts/                         # Script hỗ trợ kiểm định, seed & backup MySQL
    └── tests/                           # Bộ kiểm thử web (test_web.py, test_mysql.py, conftest.py)
```

---

## 7. Hướng dẫn cài đặt, kiểm thử và khởi chạy với `uv`

### Bước 1: Cài đặt môi trường từ `pyproject.toml` & `uv.lock`
Đảm bảo đã cài [uv](https://docs.astral.sh/uv/) và chạy tại thư mục gốc `DemandCast/`:
```bash
uv sync
```

### Bước 2: Chạy bộ kiểm thử tự động (`pytest`)
Xác minh toàn bộ 7 trang web, các REST API, suy luận trực tiếp 48 đặc trưng từ `v3_direct_7d_best.json`, 13 biểu đồ PNG động qua `/report-figures/...` và kiểm tra mã băm SHA-256 của dữ liệu Gold:
```bash
uv run pytest web/tests -v
```

### Bước 3: Khởi chạy ứng dụng Web RetailIQ
```bash
uv run python web/app.py
```
Mở trình duyệt tại: **http://127.0.0.1:5000**

Nếu cổng `5000` đang bận, đổi cổng bằng biến môi trường `PORT`:
```bash
PORT=5001 uv run python web/app.py
```

Các trang chính trên giao diện web:
- `/` và `/dashboard` — Tổng quan kinh doanh, thang đo 4 cấp & biểu đồ tổng hợp `NB07–NB08`.
- `/products` — Danh mục Top 50 Canonical SKUs kèm phân nhóm ổn định `NB11` (`AX/AY/AZ`) & ROP `NB13`.
- `/forecast` — Chạy dự báo trực tiếp 7 ngày bằng `v3_direct_7d_best.json` trên đủ 28 cửa sổ Test.
- `/analytics` — Bảng Benchmark `NB04–NB08` và toàn bộ kiểm chứng khoa học `NB09–NB12` kèm biểu đồ PNG trực tiếp từ `reports/`.
- `/inventory` — Chiến lược tối ưu tồn kho `NB13` (3 biểu đồ chiến lược + bảng ABC-XYZ) và quản lý tồn kho MySQL.
- `/alerts` — Khuyến nghị ROP động Top 50 SKU (`NB13`) và kế hoạch bổ sung hàng.

> **Tùy chọn bật sổ cái tồn kho MySQL:** Sao chép `web/.env.example` thành `web/.env`, điền `DATABASE_URL` (`mysql+pymysql://...`), sau đó khởi tạo bảng không phá hủy bằng:
> ```bash
> PYTHONPATH=web uv run flask --app app init-db
> PYTHONPATH=web uv run flask --app app seed-data
> ```

### Bước 4: Mở Jupyter Lab để xem 13 Notebooks nghiên cứu
```bash
uv run jupyter lab notebooks/
```
*(hoặc sử dụng kernel `.venv` trực tiếp trong VS Code / Antigravity IDE)*
