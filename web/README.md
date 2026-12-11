# RetailIQ — Dự báo nhu cầu và quản lý tồn kho

Đồ án CDIO phân tích Online Retail II, dự báo doanh số theo SKU trong 7 ngày bằng Random Forest và minh họa quản lý tồn kho qua website Flask. Giao diện gồm Dashboard, Products, AI Forecast, Inventory, Alerts và Model Analytics; hỗ trợ sáng/tối và tài nguyên frontend offline.

**Đây là dự báo minh họa trên lịch sử năm 2011.** Online Retail II không cung cấp tồn kho thực tế. Bản sao MySQL bàn giao có tồn kho mô phỏng cho cả **50 SKU**, trong đó `21212` có **630 đơn vị**, ngưỡng sắp hết **80** và tồn kho an toàn **50**. Trên database khởi tạo mới, `NULL` biểu thị chưa nhập số dư; 0 biểu thị hết hàng.

## Kiến trúc

Trình duyệt → Flask routes/API → services → MySQL (Flask-SQLAlchemy, PyMySQL). `forecast_service.py` nạp pipeline `models/best_model.joblib`, tạo lag/rolling từ lịch sử và dự báo đệ quy 7 ngày. Website dùng CSV xử lý và báo cáo có sẵn; không cần chạy Notebook hoặc huấn luyện lại để mở website. Waitress phục vụ ứng dụng trên Windows. Bootstrap 5.3.3 và Chart.js 4.4.8 được lưu cục bộ, kèm license.

MySQL là database chính thức, **không có SQLite fallback**. Bảy bảng InnoDB: `products`, `daily_sales`, `inventory`, `inventory_settings`, `stock_movements`, `forecast_runs`, `forecast_results`. Tồn kho và sổ giao dịch lưu trong MySQL; dự báo có thể đọc lại qua phiên Flask mới. Đề xuất nhập hàng = `max(0, ceil(tổng dự báo 7 ngày + tồn an toàn - tồn hiện tại))` khi đủ dữ liệu.

## Cấu trúc bản nộp

```text
RetailIQ_Submission/
├── 01_EDA_Online_Retail_II.ipynb
├── 02_Data_Preprocessing.ipynb
├── 03_Machine_Learning.ipynb
├── app.py / forecast_service.py
├── retailiq/             # Python, templates, CSS/JS, vendor offline, product_names.json
├── data/                 # Excel gốc và 4 CSV processed
├── models/               # best_model.joblib và model_metadata.json
├── reports/              # CSV đánh giá và biểu đồ gốc
├── database/             # SQL snapshot demo, hướng dẫn phục hồi
├── scripts/              # Catalog, vendor, kiểm tra MySQL và chạy tests
├── tests/                # Unit/API và tích hợp MySQL rollback
├── verification/         # SHA256, JUnit, báo cáo MySQL/UI/đóng gói và ảnh
├── requirements*.txt / .env.example / .gitignore
├── SOURCE_MANIFEST.json  # SHA256 từng file của bản nộp
└── README.md / CLEANUP_REPORT.md
```

Excel gốc khoảng 45,6 MB được giữ vì Notebook 01 và 02 đọc trực tiếp. Không kèm `.venv`, `.env`, mật khẩu, cache hoặc backup phát triển. Script QA chỉ phục vụ phát triển được giữ ở project gốc; xem `CLEANUP_REPORT.md` để biết danh sách loại khỏi bản nộp.

## Yêu cầu và dependency

Môi trường đã xác minh: **Windows, CPython 3.13.7 64-bit, MySQL Server 8.4.9**. Ưu tiên Python 3.13; các phiên bản Python khác chưa được kiểm chứng. Cần Internet khi cài Python packages; sau khi cài đủ, website dùng tài nguyên frontend offline.

| Tệp | Mục đích |
|---|---|
| `requirements-web.txt` | Flask, MySQL driver, Waitress và thư viện nạp model/CSV/Excel |
| `requirements-ml.txt` | 3 Notebook: pandas, NumPy, scikit-learn, joblib, openpyxl, matplotlib, XGBoost, IPython/Jupyter |
| `requirements-test.txt` | Website và pytest |
| `requirements.txt` | Toàn bộ web + ML + kiểm thử |
| `requirements-lock-windows-py313.txt` | Phiên bản trực tiếp/gián tiếp từ môi trường sạch để tái lập |

Phiên bản lõi khớp `models/model_metadata.json`: pandas **3.1.0**, NumPy **2.5.4**, scikit-learn **1.9.1**, joblib **1.6.0**, XGBoost **3.4.1** (cho Notebook so sánh mô hình). Không nâng/hạ scikit-learn/joblib tùy ý khi nạp artifact. Chỉ nạp file joblib đáng tin cậy. Requirements được lập theo imports thực tế, không lấy toàn bộ thư viện từ `.venv` phát triển.

## Cài mới trên Windows PowerShell

Giải nén ZIP, mở PowerShell trong thư mục `RetailIQ_Submission`:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
# Chỉ chạy website:
.\.venv\Scripts\python.exe -m pip install -r requirements-web.txt
# Hoặc cài đầy đủ Notebook + website + tests:
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Có thể dùng lock thay cho requirements.txt trên Windows/Python 3.13:
# .\.venv\Scripts\python.exe -m pip install -r requirements-lock-windows-py313.txt
.\.venv\Scripts\python.exe -m pip check
Copy-Item .env.example .env
```

Không cần kích hoạt venv vì các lệnh gọi trực tiếp Python bên trong venv. Nếu đã có `.env`, giữ cấu hình đó; không chép mẫu đè lên. Sửa `.env` bằng trình soạn thảo, không gửi nội dung vào chat/log:

```dotenv
DATABASE_URL=mysql+pymysql://retailiq:YOUR_URL_ENCODED_PASSWORD@127.0.0.1:3306/retailiq?charset=utf8mb4
SECRET_KEY=replace-with-a-long-random-string
HOST=127.0.0.1
PORT=5000
```

URL-encode ký tự đặc biệt của mật khẩu, ví dụ `@` → `%40`. Tạo khóa bằng `python -c "import secrets; print(secrets.token_hex(32))"`, rồi lưu riêng trong `.env`. Không commit `.env` hoặc đưa khóa thật vào tài liệu.

## Tạo MySQL và dữ liệu ban đầu

Cài MySQL Server 8.4, bảo đảm dịch vụ đang chạy. Mở MySQL Command Line Client hoặc Workbench bằng tài khoản quản trị. Tạo database và tài khoản ứng dụng với mật khẩu riêng tại máy mới:

```sql
CREATE DATABASE IF NOT EXISTS retailiq CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- Thay placeholder cục bộ trước khi thực thi, không dùng làm mật khẩu thật.
CREATE USER 'retailiq'@'localhost' IDENTIFIED BY 'CHOOSE_A_PRIVATE_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX, REFERENCES ON retailiq.* TO 'retailiq'@'localhost';
```

Điền tài khoản tương ứng trong `.env`; không cấp quyền toàn server. Nếu tài khoản/database đã tồn tại, không tạo lại hoặc reset. Chọn **một** cách khởi tạo:

**A — Môi trường mới, tồn kho chưa nhập (khuyến nghị để học/thử):**

```powershell
.\.venv\Scripts\python.exe -m flask --app app init-db
.\.venv\Scripts\python.exe -m flask --app app seed-data
```

`init-db` tạo bảng còn thiếu, không drop. `seed-data` nhập đúng 50 SKU và 36.656 dòng doanh số, chạy lại không tạo trùng; không reset số dư/cài đặt/sổ giao dịch đã có. Tồn kho ban đầu để trống (`NULL`); người dùng nhập và đánh dấu mô phỏng trên giao diện.

**B — Khôi phục bản demo có đủ 50 SKU (khuyến nghị để bảo vệ):** tạo một database **mới, rỗng** trong MySQL. Ví dụ, dùng tên `retailiq_demo` với charset `utf8mb4` và collation `utf8mb4_unicode_ci`. Từ thư mục có `app.py`, chạy lệnh sau, nhập mật khẩu quản trị khi được hỏi, rồi đặt tên database và tài khoản ứng dụng tương ứng trong `.env`:

```powershell
mysql --host=127.0.0.1 --user=root --password --execute="SOURCE database/retailiq_full_backup.sql" retailiq_demo
```

Dùng đường dẫn đầy đủ tới `mysql.exe` nếu lệnh chưa nằm trong PATH. File SQL chứa cấu trúc và dữ liệu của 7 bảng ứng dụng. Import vào schema rỗng thay cho `init-db` và `seed-data`. Nếu đã có database đang sử dụng, chọn tên khác cho bản khôi phục. Quyền tài khoản ứng dụng cần được cấp trên đúng schema mới.

### Bổ sung dữ liệu demo trên database đã khởi tạo

Nếu đang dùng bản sao SQL đầy đủ ở trên, có thể bỏ qua mục này. Trên một schema có các SKU chưa nhập tồn, xem trước rồi mới chạy seed:

```powershell
.\.venv\Scripts\python.exe -B scripts/seed_demo_inventory.py
.\.venv\Scripts\python.exe -B scripts/seed_demo_inventory.py --apply --backup ../backup/retailiq_before_demo_seed.sql
```

Script dùng seed cố định `20261207`, lập hồ sơ tồn dựa trên dự báo 7 ngày, bảo toàn số dư đã có và bỏ qua SKU `21212`. Mỗi SKU mới chỉ có một bản ghi **số dư mở đầu mô phỏng** ở thời điểm seed. Tồn an toàn và ngưỡng đã thiết lập cũng được giữ. Nếu dự báo minh họa của các SKU còn lại bị thiếu, script sử dụng dịch vụ dự báo hiện có để bổ sung. Khi không còn gì cần bổ sung, chạy lại sẽ bỏ qua cả sao lưu lẫn ghi MySQL. Với schema tạo từ CSV, hãy dùng giao diện để khởi tạo SKU 21212 hoặc khôi phục snapshot đầy đủ.

Để ghi lần đầu, cần `mysqldump` trong PATH và đường dẫn `--backup` chưa tồn tại. Script sao lưu trước rồi ghi trong một transaction. Có thể xuất thủ công một bản SQL mới bằng `scripts/backup_mysql.py <đường-dẫn-mới.sql>`. Giữ bản sao trước seed ở vị trí riêng.

### Đọc cảnh báo khi demo

Trong **Cảnh báo & nhập hàng**, lọc **Đủ hàng**, **Theo dõi**, **Cao** hoặc **Khẩn cấp**. Bản bàn giao lần này có lần lượt 17, 11, 11 và 11 SKU. **Theo dõi** là trường hợp kho đủ cho nhu cầu dự báo, nhưng lượng còn lại sau 7 ngày thấp hơn tồn an toàn. **Cao** là số dư thấp hơn nhu cầu dự báo. **Khẩn cấp** là hết hàng và có nhu cầu bổ sung. Nhãn **Sắp hết** ở trang quản lý kho sử dụng ngưỡng sắp hết riêng.

## Chạy website

```powershell
.\.venv\Scripts\python.exe app.py
```

Mở <http://127.0.0.1:5000/>. Dừng bằng `Ctrl+C`. Nếu cổng đã có ứng dụng, đổi `PORT` trong `.env`. Khi thiếu MySQL, trang vẫn hiển thị phần dữ liệu CSV/ML hỗ trợ; thao tác lưu tồn kho cần MySQL. Trang Forecast sử dụng mốc **10/12/2011**, dự báo đến 16/12/2011, không phải dự báo hiện tại.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
# Unit/API; bài tích hợp sẽ SKIP nếu chưa opt-in:
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
# Kiểm tra 6 trang, dự báo đã lưu, tồn kho và đề xuất của đủ 50 SKU:
.\.venv\Scripts\python.exe -B scripts/verify_demo_inventory.py
```

`verify_demo_inventory.py` dùng các yêu cầu GET để đối chiếu bản demo chuẩn. Nếu cần chạy bài tích hợp có ghi, dùng một database riêng có tên kết thúc `_test`, khởi tạo từ CSV để còn ít nhất một SKU có tồn kho `NULL`, rồi cấu hình kết nối qua `RETAILIQ_TEST_DATABASE_URL` trước khi chạy pytest. Bài tích hợp rollback giao dịch khi kết thúc. Bản demo có đủ 50 SKU nên không dùng trực tiếp cho fixture cần tồn kho `NULL`.

Kết quả đóng gói nằm trong `CLEANUP_REPORT.md`, `verification/submission-validation.json`, `verification/dependency-audit.json` và `verification/test-results-mysql.xml`. `MYSQL_VALIDATION.md`, `UI_POLISH.md` và ảnh là bằng chứng từ giai đoạn phát triển, không phải một lần kiểm thử UI mới khi đóng gói.

## Chạy lại Notebook

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-ml.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Khởi chạy từ thư mục gốc, mở lần lượt Notebook 01 → 02 → 03. Notebook đọc đường dẫn tương đối `data/online_retail_II.xlsx`. Khi thực thi, Notebook có thể ghi lại CSV processed, báo cáo và mô hình. Để giữ artifact bàn giao, chạy Notebook trên **bản sao riêng**. Quá trình đóng gói chỉ phân tích source cell/import, không thực thi hoặc sửa Notebook, không huấn luyện lại.

Giới hạn: ngày không ghi nhận doanh số chưa chứng minh nhu cầu bằng 0; có ngày cả công ty không có giao dịch; ngày cuối có thể chưa đủ. Không có tồn kho thực để đánh giá stockout. Metric, biểu đồ và mô hình gốc được giữ nguyên để báo cáo trung thực chất lượng dự báo.
