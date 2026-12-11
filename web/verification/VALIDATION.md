# RetailIQ — kết quả kiểm tra thực tế

Ngày thực hiện: **06/11/2026 (Asia/Saigon)**. Môi trường: Windows, Python 3.13 trong `.venv` hiện có. Không retrain mô hình; không cấu hình database thay người dùng.

## Kết quả tự động

Lệnh:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --junitxml=verification/test-results.xml
```

**46 passed, 1 skipped.** Chi tiết máy đọc được: `test-results.xml`.

- Sáu trang HTML và API đọc dữ liệu trả HTTP 200.
- Danh mục đúng 50 SKU theo CSV đã tiền xử lý; 50 tên thật lấy từ workbook nguồn.
- 36.656 dòng SKU/ngày; 739 ngày lịch sử cấp toàn bộ tập; tổng **1.564.597 đơn vị bán ghi nhận**. Không hiểu đây là doanh thu tiền tệ hay doanh số hiện tại.
- Dự báo web khớp `predict_from_saved_model()` trên cùng lịch sử/ngày/SKU, dung sai số thực `atol=1e-10`, `rtol=1e-12`. Có thể lệch cỡ `1e-14` do tổng hợp song song các cây Random Forest.
- Dự báo cho đủ 50 SKU cho ra 350 giá trị hữu hạn, không âm, đúng 10–16/12/2011.
- Chỉ có KPI tổng dự báo khi đủ 50 SKU; không tổng hợp một SKU thành KPI toàn hệ thống.
- SKU sai, ngày sai/thiếu lịch sử/ngày nằm trong giai đoạn fit, danh sách rỗng/trùng đều bị từ chối.
- Core từ chối lịch sử ngắn hoặc đứt ngày; thêm dữ liệu thực tế trong tương lai không thay đổi dự báo.
- Search tên/mã, sắp xếp, phân trang và validation query hoạt động.
- Input tồn kho âm, số thập phân, boolean, chuỗi, vượt giới hạn bị từ chối trước khi gọi MySQL.
- CSRF hoạt động; các API kho trả 503 có thông báo cấu hình khi chưa có MySQL.
- Metrics đọc từ CSV gốc; WAPE không xác định trả `null`, giao diện hiển thị “—”.
- Không cho cấu hình SQLite; CLI từ chối init/seed khi thiếu DATABASE_URL.
- SHA-256 của mọi Notebook, file processed, artifact, metadata, báo cáo và `forecast_service.py` khớp manifest ghi trước triển khai.
- Tất cả tài nguyên frontend cục bộ trả 200; MIME JavaScript là `text/javascript` để hoạt động với `nosniff` trên Windows.

`python -m pip check`: **No broken requirements found**. `node --check retailiq/static/js/app.js`: kết thúc mã 0.

## Kiểm tra thật trong trình duyệt

Đã chạy Waitress tại `http://127.0.0.1:5000`, mở ứng dụng trong trình duyệt của Codex và thực hiện thao tác UI thật:

1. Dashboard: số liệu từ API, biểu đồ lịch sử, biểu đồ top SKU, insights, thay khoảng thời gian 30 ngày.
2. Products: tìm `21212`, mở modal thấy đúng tên và lượng bán; xem biểu đồ lịch sử; tìm không có kết quả thấy empty state; phân trang sang các sản phẩm 11–20.
3. Forecast: chọn `21212`, bấm dự báo, có 7 dòng từ 10 đến 16/12/2011 và biểu đồ lịch sử/dự báo. Giá trị theo ngày (hiển thị 4 chữ số thập phân): **0; 45,7007; 89,5820; 79,7858; 154,8946; 101,4400; 107,8887**. Không phải giá trị gán cứng.
4. Forecast: bấm dự báo đủ 50 SKU; Dashboard nhận đủ độ phủ và tổng dự báo khoảng **15.405,1** đơn vị (chỉ hiển thị làm tròn).
5. MySQL chưa cấu hình: Inventory và Alerts hiển thị trạng thái thiếu kết nối, không có số dư hoặc đề xuất giả. Mở hướng dẫn cấu hình từ ngay trong trang.
6. Model Analytics: số WAPE Test **77,9078%** trong bảng, KPI **77,91%**; chuyển sensitivity sang Baseline, thấy nhóm không ghi nhận bán có MAE 0 và WAPE “—”.
7. Chuyển dark/light, thu gọn/mở sidebar desktop, mở sidebar mobile, xem thông báo kết nối.
8. Bấm xuất danh sách, trình duyệt tải thành công `retailiq-50-real-products.csv`.

Responsive: kiểm tra **cả 6 trang × 4 kích thước**: 1440×1000, 1024×768, 768×1024, 390×844. Mỗi lần đều đợi nội dung thật hoặc trạng thái thiếu kết nối. **24/24 không tràn ngang toàn trang** (`documentElement.scrollWidth == clientWidth`). Bảng có vùng cuộn ngang riêng trên màn hình hẹp. Số đo: `responsive-checks.json`. Có ảnh thực tế trong `screenshots/`.

Đã sửa lỗi Windows ánh xạ `.js` thành `text/plain`, gây trình duyệt chặn JavaScript khi bật `nosniff`; thêm MIME rõ ràng và version tệp static để tránh cache cũ. Kiểm tra console ở các luồng sản phẩm, dự báo, kho và báo cáo không ghi nhận error/warn.

## Chưa được xác minh — cần MySQL thật

**1 bài integration test được SKIPPED do chưa có `RETAILIQ_TEST_DATABASE_URL`.** Không dùng SQLite hoặc mock DB để báo PASS.

Chưa chạy trên server MySQL thực: tạo bảng, nhập 36.656 dòng bán hàng, seed lặp, lưu/đọc forecasts qua DB, tồn ban đầu, nhập/xuất/điều chỉnh, số dư không âm trong transaction, ledger nhất quán, idempotency, lưu ngưỡng, tính đề xuất và nhập kho từ đề xuất. Code và test opt-in đã hoàn thiện nhưng kết nối/driver/SQL trên MySQL thật vẫn cần xác minh theo README. Chưa kiểm thử tải/concurrency nhiều client thực.

Cảnh báo Pandas `Timestamp.dayofweek` phát sinh từ file dự báo gốc được bảo vệ; chỉ là deprecation warning, không làm test thất bại. Không sửa tài nguyên ML để bỏ cảnh báo.

Ứng dụng chưa có đăng nhập, phân quyền hoặc cấu hình triển khai công khai. Đây là phạm vi demo cục bộ theo yêu cầu; server phục vụ kiểm tra được dừng khi kết thúc bàn giao. Chạy `python app.py` để mở lại; cache dự báo RAM sẽ cần chạy lại nếu chưa có MySQL.
