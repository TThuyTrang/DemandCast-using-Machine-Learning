# RetailIQ — kiểm thử MySQL thật

Ngày: **06/11/2026, Asia/Saigon**. Server: **MySQL 8.4.9 trên Windows**. Database: `retailiq`, dùng `DATABASE_URL` và `SECRET_KEY` trong `.env`. Không ghi thông tin bí mật vào báo cáo hoặc log bàn giao.

## Kết luận

**PASS: 47 bài kiểm thử, 0 FAIL, 0 SKIP**, trong đó bài integration chạy trực tiếp với MySQL cấu hình. **28 kiểm tra chéo chỉ đọc PASS**, gồm dữ liệu seed, phiên Flask mới, lịch sử dự báo và ledger. Không dùng SQLite/mock database để thay kiểm tra MySQL.

Server Flask/Waitress đã khởi động và được dùng để thao tác trình duyệt thật tại `http://127.0.0.1:5000`. Dữ liệu đã commit được đọc lại sau tải lại trang và từ một tiến trình Flask mới, không phụ thuộc RAM của server đang chạy.

## Khởi tạo và seed

Đã dùng `init-db` và `seed-data` hiện có qua Flask CLI runner, chạy seed **hai lần**:

| Bảng | Số bản ghi sau seed |
|---|---:|
| products | 50 |
| daily_sales | 36.656 |
| inventory | 50, số dư NULL |
| inventory_settings | 50 |
| stock_movements | 0 |
| forecast_runs | 0 |
| forecast_results | 0 |

Cả 7 bảng là **InnoDB**, có PK/FK/index/CHECK theo ORM. Seed hai lần không trùng dữ liệu. Sau đó đối chiếu đủ 36.656 dòng trong DB với CSV gốc: **StockCode, Date, DailyQuantity, DataSplit đều khớp**, chuẩn hóa ngày về ISO để so sánh giá trị thay vì khác biệt dtype/resolution giữa DATE và pandas.

## Lỗi tìm thấy và đã sửa

1. **Lỗi MySQL 3780 khi tạo FK:** bảng products dùng `utf8mb4_0900_ai_ci`, các bảng con kế thừa collation của database khác. Đã cấu hình cùng `utf8mb4_unicode_ci` trên cả 7 model. Hai bảng gốc được tạo trước lúc lỗi (`products`, `forecast_runs`) đều được kiểm tra là rỗng trước khi ALTER collation; không DROP, không xóa/tạo lại database. MySQL yêu cầu charset và collation giống nhau cho FK dạng chuỗi: [MySQL 8.4 FOREIGN KEY constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html).
2. **Độ chính xác lưu dự báo:** đổi cột quantity từ FLOAT sang DOUBLE trong model và DB bằng ALTER mở rộng kiểu. Kết quả đọc lại từ DB khớp dịch vụ gốc ở `atol=1e-10`, `rtol=1e-12`.
3. **Phân biệt dữ liệu kiểm thử:** thêm checkbox nhập tồn mô phỏng; lưu nguồn bằng nhãn `[SIMULATION] ` trong giao dịch initial, tự kế thừa ở mọi giao dịch sau. API xuất `is_simulated`/`data_label`; UI có nhãn từng SKU và thông báo tổng KPI có bao gồm mô phỏng. Không thêm số dư giả dưới nhãn dữ liệu thực.

Không thay đổi công thức ML, Notebook, CSV nguồn, artifact, metadata hoặc báo cáo ML được bảo vệ. Bài checksum nguồn tiếp tục PASS.

## Luồng có commit qua trình duyệt

Chỉ SKU **21212 — PACK OF 72 RETROSPOT CAKE CASES** được nhập số dư để kiểm thử. Toàn bộ là **Dữ liệu mô phỏng**, không phải kết quả kiểm kê thực tế.

| Thao tác | Biến động | Số dư | Kết quả |
|---|---:|---:|---|
| Tồn kho ban đầu, chọn mô phỏng | +100 | 100 | PASS, còn sau reload |
| Nhập hàng | +20 | 120 | PASS |
| Xuất hàng | −30 | 90 | PASS |
| Thử xuất 91 | Không ghi | 90 | PASS, HTTP 409, không thêm ledger |
| Điều chỉnh về 75 | −15 | 75 | PASS, còn sau reload |
| Thiết lập threshold=80, safety_stock=50 | — | 75 | PASS, Sắp hết |
| Chạy Random Forest 10–16/12/2011 | — | 75 | PASS, lưu MySQL 1 run / 7 results |
| Xem đề xuất: ceil(max(0, 579,2915969677721 + 50 − 75)) | — | 75 | PASS, đề xuất 555, ưu tiên Cao |
| Xác nhận nhập từ đề xuất | +555 | 630 | PASS |
| Reload Alerts | — | 630 | PASS, đề xuất 0, Đủ hàng |

Nhật ký cuối có **5 giao dịch**, tổng delta = 630, số dư cuối = 630. Mọi note đều có `[SIMULATION]`. Xuất vượt tồn không tạo bản ghi. **49 SKU khác vẫn NULL**, không có đề xuất giả khi thiếu tồn kho.

Kết quả demo đã commit được giữ lại để người dùng xem trên website; không tự xóa nhật ký hoặc đặt lại số dư sau kiểm thử. SKU này tiếp tục mang nhãn mô phỏng khi điều chỉnh số lượng sau này.

## Kiểm thử tự động và đối chiếu độc lập

Lệnh đã chạy:

```powershell
.\.venv\Scripts\python.exe scripts/run_mysql_tests.py
.\.venv\Scripts\python.exe scripts/verify_mysql_live.py --expected-balance 75
# Sau xác nhận nhập 555 qua UI:
.\.venv\Scripts\python.exe scripts/verify_mysql_live.py --expected-balance 630
.\.venv\Scripts\python.exe scripts/run_mysql_tests.py
```

Fixture opt-in trên DB cấu hình chỉ dùng các bảng InnoDB đã có. Mọi write của test tự động, kể cả commit bên trong service/seed, được bao bởi transaction ngoài và savepoint, rồi **rollback**. Snapshot số bản ghi và checksum số dư/thiết lập trước/sau bằng nhau: `operational_data_unchanged=true`. Test dùng SKU chưa nhập tồn khác với SKU demo đã commit, không ghi đè số dư người dùng.

Bài MySQL kiểm tra seed lặp không reset số dư/thiết lập, tồn ban đầu, chống retry UUID trùng, từ chối UUID đổi payload, nhập/xuất/điều chỉnh, từ chối âm và ledger không đổi khi bị từ chối, thiết lập ngưỡng, lưu/đọc forecast không có cache RAM, precision DOUBLE, công thức đề xuất, hết hàng/ưu tiên khẩn cấp và nhập đủ để đề xuất về 0. Những bài Flask/ML còn lại tiếp tục PASS.

Kiểm tra chỉ đọc tạo **app mới/phiên mới**: sáu trang và chín API trả HTTP 200; MySQL ready; số dư 630 còn nguyên; 7 dự báo đọc từ MySQL khớp `predict_from_saved_model`; toàn bộ dữ liệu seed khớp CSV; tổng ledger bằng số dư; 49 SKU chưa nhập được báo thiếu dữ liệu. Không có số liệu dự báo năm 2026.

File chứng cứ:

- `mysql-setup.json`: kết nối, sửa collation rỗng, init/seed lặp, engine và số bản ghi.
- `test-results-mysql.xml`: 47 bài pytest, 0 lỗi/thất bại/bỏ qua.
- `mysql-test-safety.json`: trạng thái trước/sau và xác nhận rollback.
- `mysql-before-replenishment.json`: số dư 75, dự báo và đề xuất 555.
- `mysql-live.json`: số dư 630, đề xuất 0, 28 kiểm tra chéo PASS.
- `screenshots/inventory-mysql.jpg`: giao diện thật sau kiểm thử.

**Giới hạn còn lại:** chưa kiểm thử tải nhiều người dùng đồng thời; chưa có đăng nhập/phân quyền theo phạm vi demo cục bộ. Cảnh báo deprecation `Timestamp.dayofweek` từ file ML gốc vẫn được giữ để không sửa tài nguyên bảo vệ. Không có lỗi kiểm thử tồn đọng.
