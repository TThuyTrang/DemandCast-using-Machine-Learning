# RetailIQ — Premium UI/UX polish

Ngày: **06/11/2026, Asia/Saigon**. Nâng cấp trên ứng dụng Flask/MySQL hiện có; giữ nguyên API, schema và nghiệp vụ. Website: [RetailIQ](http://127.0.0.1:5000/).

## Những thay đổi đã triển khai

- **Design system:** chữ nội dung/bảng 12–15px, tiêu đề card 16–18px, KPI 29–38px tùy breakpoint; chữ phụ sáng/rõ hơn; thống nhất khoảng cách, bo góc, border và button. Giữ navy/teal, hỗ trợ blue/violet và Light Mode.
- **Tương tác:** vùng bấm 38–44px, focus ring rõ, modal fade/scale 160–180ms, card entrance ngắn có stagger, hover nhẹ. KPI hiển thị giá trị thực ngay và chỉ animate khi giá trị thay đổi. Giữ instance Chart.js khi đổi bộ lọc để cập nhật nhẹ nhàng.
- **Dashboard:** tooltip ngày đầy đủ, số có định dạng Việt Nam, legend/axis dễ đọc hơn; giữ 30/90/365 ngày; thêm độ phủ dự báo và giải thích rõ SKU chưa nhập tồn chưa thể đánh giá an toàn/hết hàng.
- **Products:** bảng, search/filter, pagination, action và modal được áp dụng typography mới; loading khi gọi API; modal có focus phù hợp và Escape trả focus về nút mở.
- **AI Forecast:** bộ chọn SKU có tìm tên/mã, danh sách thật, điều khiển ↑/↓/Enter/Escape, empty state có CTA, overlay loading và trạng thái API lỗi/thành công. Khóa bộ chọn khi đang chạy để tránh lệch SKU/kết quả, bỏ qua response cũ khi đổi SKU nhanh. Ngày hiển thị rõ `10/12/2011` theo ngày/tháng/năm; API vẫn nhận `2011-12-10`. Giá trị mô hình giữ nguyên.
- **Inventory:** phân trang 10 SKU trên tập 50 SKU từ API, kết hợp tìm kiếm/lọc; phân biệt chưa nhập, hết hàng và mô phỏng; modal nhập/xuất/điều chỉnh có tiêu đề và hướng dẫn theo loại; lỗi có focus và thông báo từ backend.
- **Alerts:** giữ số lượng gợi ý từ API, thêm phần “Vì sao?” theo dữ liệu và ưu tiên; giữ bộ lọc; nhắc thiếu dữ liệu chưa thể kết luận tình trạng, không tự đặt hàng.
- **Model Analytics:** chuyển biểu đồ MAE/RMSE/WAPE từ các cột CSV/API hiện có; thêm details từng mô hình, tăng legend/tooltip/font; giữ Random Forest được chọn trên Validation, WAPE Test 77,91% và các giới hạn.
- **Responsive/accessibility:** sidebar overlay từ tablet trở xuống, focus trap khi mở và Escape trả focus; bảng có vùng cuộn nhận bàn phím, hướng dẫn cuộn; hỗ trợ `prefers-reduced-motion` trong CSS/Chart.js; sửa grid min-width để canvas co lại khi resize từ desktop sang mobile.

Không thêm thư viện. Không dùng hình mockup để thay giao diện. Không thay công thức, dự báo, tồn kho hoặc metrics để trình bày.

## File thay đổi

Frontend:

```text
retailiq/static/css/polish.css        # Mới: lớp design/motion/responsive
retailiq/static/js/app.js             # Tương tác UI; giữ endpoint và payload nghiệp vụ
retailiq/templates/base.html         # Stylesheet, navigation/focus/ARIA
retailiq/templates/dashboard.html    # Độ phủ và dữ liệu thiếu
retailiq/templates/forecast.html     # SKU picker, loading, empty/error feedback
retailiq/templates/inventory.html    # Pagination, giải thích trạng thái
retailiq/templates/alerts.html       # Giải thích ưu tiên
retailiq/templates/analytics.html    # Metric switcher, details
```

Products nhận thiết kế chung qua CSS/JS, không cần viết lại template. `app.css` cũ được giữ nguyên. Các template/component còn lại và vendor assets không bị viết lại.

Hỗ trợ kiểm tra/bàn giao:

```text
scripts/ui_checkpoint.py             # Sao lưu và checksum chỉ đọc
scripts/serve_ui_qa.py                # Server QA rollback-only trên port 5001
verification/ui-polish-checkpoint.json
verification/ui-polish-integrity.json
verification/ui-polish-responsive.json
verification/ui-polish-resize.json
verification/ui-polish-contrast.json
verification/ui-polish-browser-checks.json
verification/UI_POLISH.md
verification/screenshots/ui-polish/
```

## Kết quả kiểm tra

| Phần kiểm tra | Kết quả |
|---|---|
| Bộ pytest MySQL hiện có | **47 PASS / 0 FAIL / 0 SKIP** |
| JavaScript syntax, `node --check` | PASS |
| 6 trang × 1440/1366/768/390px × 2 theme | **48/48 PASS**, không tràn ngang, không có lỗi tải dữ liệu |
| Resize trực tiếp khi trang đã có dữ liệu, 6 trang × 4 kích thước | **24/24 PASS** sau sửa min-width/canvas |
| 48 cặp màu chữ/nền từ token trên 3 surface | **48/48 ≥ 4,5:1**, thấp nhất **4,76:1** |
| Chọn SKU bằng tìm kiếm và Enter/Escape | PASS, cả trường hợp không tìm thấy SKU |
| Dự báo một SKU và toàn bộ 50 SKU qua API thật | PASS trong server QA rollback-only |
| Kết quả Forecast đã lưu trên server chính | Đọc lại đủ 7 ngày; tổng 579,29; nhãn lịch sử đúng |
| Giao dịch kho qua UI trên SKU test riêng | PASS, gồm ngăn xuất âm và focus tại lỗi |
| Modal sản phẩm Escape/focus trở lại nút mở | PASS |
| Sidebar mobile Shift+Tab/Escape/focus trở lại | PASS |
| Model metric switch MAE/RMSE/WAPE và sensitivity Baseline | PASS |
| Console trên các luồng UI đã kiểm tra | Không ghi nhận JS error/warn |
| Tải CSV qua trình duyệt trong lượt polish | **CHƯA XÁC MINH**: quyền tải tệp bị từ chối, không thử lại |

Phạm vi đo tương phản: text/muted/subtle và màu nhấn trên bg/surface/surface-2, theo luminance của token thực trong hai theme. Chi tiết số đo có trong `ui-polish-contrast.json`.

CSV vẫn dùng nguyên hàm xuất CSV hiện có và endpoint đọc dữ liệu. Bước tải file xuống trình duyệt không được đánh dấu PASS vì quyền tải đã bị từ chối. Không dùng browser khác hoặc cách khác để vượt quyết định đó.

Pytest ghi nhận 42 cảnh báo deprecation từ dịch vụ dự báo gốc; file ML được bảo vệ vẫn được giữ nguyên.

## An toàn dữ liệu

Trước sửa đã tạo backup frontend và SHA-256:

**`verification/backups/ui-before-polish-20261106.zip`**

Archive gồm 13 file HTML/CSS/JS gốc, không chứa `.env`, mật khẩu hoặc SECRET_KEY. Checkpoint còn ghi hash của **27 file backend/ML được bảo vệ**, cùng **toàn bộ nội dung và số bản ghi của 7 bảng** theo thứ tự primary key.

Server QA riêng dùng MySQL thật, một worker, transaction bên ngoài và SQLAlchemy savepoint. Commit của service trong QA chỉ kết thúc savepoint; khi dừng QA, toàn bộ dữ liệu test rollback. Chỉ SKU chưa nhập tồn `20685` được dùng cho giao dịch UI test: 10 → 15 → 11 → 8; thử xuất 12 khi còn 11 bị từ chối. Không thao tác ghi vào SKU demo `21212`.

Các lần chạy forecast trong QA cũng nằm trong transaction này; không để lại forecast_runs/results mới trong DB vận hành. Bộ 47 bài MySQL dùng cơ chế rollback sẵn có. Giá trị AUTO_INCREMENT có thể có khoảng trống do test rollback; các bản ghi và số dư được đối chiếu bằng checksum nội dung.

Kết quả cuối `ui-polish-integrity.json`: **database_unchanged=true**, **backend_and_ml_unchanged=true**. SKU `21212` vẫn **630 đơn vị mô phỏng**, safety stock 50, threshold 80; 49 SKU khác vẫn chưa nhập tồn. Mọi giao dịch/forecast đã có trước nhiệm vụ được giữ nguyên. Không sửa schema, Notebook, `forecast_service.py`, artifact, metadata, CSV hoặc báo cáo ML. Không xuất nội dung `.env` trong log/bàn giao.

## Ảnh thực tế trên dữ liệu gốc

Các ảnh dưới đây được chụp trên server chính sau khi dừng/rollback QA. Không chạy thêm dự báo hoặc giao dịch ghi trên server chính để tạo ảnh.

| Trang / kích thước | Dark | Light |
|---|---|---|
| Dashboard desktop 1440px | [Xem ảnh](screenshots/ui-polish/dashboard-desktop-dark.jpg) | [Xem ảnh](screenshots/ui-polish/dashboard-desktop-light.jpg) |
| Dashboard mobile 390px | [Xem ảnh](screenshots/ui-polish/dashboard-mobile-dark.jpg) | [Xem ảnh](screenshots/ui-polish/dashboard-mobile-light.jpg) |
| Forecast desktop 1440px | [Xem ảnh](screenshots/ui-polish/forecast-desktop-dark.jpg) | [Xem ảnh](screenshots/ui-polish/forecast-desktop-light.jpg) |
| Forecast mobile 390px, khung nhìn KPI/biểu đồ | [Xem ảnh](screenshots/ui-polish/forecast-mobile-dark.jpg) | [Xem ảnh](screenshots/ui-polish/forecast-mobile-light.jpg) |

## Chạy và hoàn tác

Chạy ứng dụng như trước: `.\.venv\Scripts\python.exe app.py`. Không cần dependency, migration hay seed bổ sung. Server QA 5001 đã dừng; server chính 5000 phục vụ UI mới.

Để kiểm tra lại trạng thái an toàn, dùng `.\.venv\Scripts\python.exe scripts/ui_checkpoint.py after`. Nếu người dùng chủ động thay đổi dữ liệu kho sau bàn giao, checksum thay đổi là đúng và báo cáo này chỉ mô tả thời điểm kiểm tra.

Nếu muốn hoàn tác frontend, dừng server rồi giải nén archive checkpoint vào thư mục dự án, chỉ khôi phục các file frontend trong archive và chạy lại server. `polish.css` mới sẽ không được base template cũ tham chiếu nữa; không cần xóa dữ liệu hoặc thay database. Chưa thực hiện hoàn tác vì đây là bản bàn giao mới.
