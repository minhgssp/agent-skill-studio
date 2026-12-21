# Ví Dụ Mẫu Đầy Đủ — Tư Vấn Xây Trợ Lý AI Video Quy Mô Cá Nhân (`Solo`)

## 1. Chốt Quy Mô, Bộ Lọc Không-AI & Kinh Tế Vòng Lặp
- **Hồ sơ quy mô áp dụng:** **Cá nhân `Solo` (`1` người)** theo `SPEC` Mục `3.7` — chỉ giữ khối lõi, bỏ toàn bộ hạ tầng doanh nghiệp `P1..P5`.
- **Kết quả Bộ lọc Không-AI (`DC1.1`):** Nối tên tệp, cắt/ghép video cuối và chuyển định dạng giao cho script FFmpeg/Python tất định; chỉ dùng AI cho viết kịch bản nháp và tóm tắt ý chính.
- **Dự toán Kinh tế Vòng lặp (`DC1.2`):** Mỗi video chạy trung bình `12x` lượt kiểm sửa kịch bản và khung ảnh; đặt **Tiêu chí Dừng** nếu chi phí quá `$0.40/video` hoặc tỷ lệ giữ dùng `< 70%` sau `12` video thử nghiệm.

## 2. Bảng Bóc Tách Nghiệp Vụ Thành Chặng IPO

| Chặng | Đầu vào (`Input` & Tin cậy) | Xử lý (`Process`: Mã vs AI) | Đầu ra (`Output` & Vùng nổ) | Kỳ vọng trọng tâm |
| :--- | :--- | :--- | :--- | :--- |
| Chặng 1: Tóm tắt & Kịch bản | Đường dẫn video nguồn + tệp giọng văn thương hiệu (tin cậy nội bộ) | AI viết kịch bản theo khuôn 4 cột (`1` lần sinh) | Bản nháp Markdown trong thư mục nháp (dễ sửa) | Đúng giọng kênh, không bịa số liệu |
| Chặng 2: Dựng ảnh tĩnh nháp | Bản nháp đã duyệt tay | Gọi công cụ sinh ảnh giá rẻ (`~$0.05/tấm`) dưới `12` công cụ | Thư mục ảnh nháp để duyệt trước khi dựng động | Chặn cháy tiền trước bước đắt |
| Chặng 3: Ghép video thành phẩm | Ảnh nháp đã người bấm duyệt | `FFmpeg` tất định ghép phụ đề/nhạc | Tệp MP4 bản nháp chờ đăng (không tự xuất bản) | Không tự đăng nhầm kênh thật |

## 3. Khối `Building Blocks` Đề Xuất (`Solo`)
- **Chiều Kỹ thuật (`Dimensions`):** `D2.1` (quy tắc giọng kênh), `D2.2` (bản đồ thư mục nháp/sản xuất), `D3.2–D3.3` (cẩm nang kịch bản & schema 4 cột), `D4.1` (`<12` công cụ), `D5.5` (cổng tiền ảnh rẻ `$0.05` trước bước video `$0.50–$2.00`), `D6.4–D6.5` (chống tráo tham số, `0-Delete` & chỉ ghi thư mục nháp), `D7.2` (xem kế hoạch & hoàn tác).
- **Kỷ luật Con người (`Disciplines`):** `DC1.1–DC1.2` (lọc Không-AI & ngân sách), `DC2.1/DC2.4` (`10` ca mẫu mù chấm đạt/trượt độc lập), `DC4.2` (tháo cùm quý).
- **Trụ cột Doanh nghiệp (`Pillars`):** `SKIP` toàn bộ `P1..P5`.

## 4. Lộ Trình Xây Đắp Dần 4 Pha & 3 Rào Bất Biến
- **Pha 0:** Thử thủ công `10` video mẫu để chốt công thức giọng kênh và đo chi phí thực.
- **Pha 1 (1–2 ngày):** Cài quy tắc nền `D2.1`, khuôn 4 cột `D3.3` và đủ **`3` Rào bất biến** (tách dữ liệu gốc/nháp, người bấm duyệt trước bước dựng đắt, trần ngân sách mỗi video).
- **Pha 2:** Gắn nút dừng/sửa kế hoạch `D7.2`, cổng tiền ảnh `$0.05` (`D5.5`) và bộ test `10` video mù (`DC2`).
- **Pha 3:** Khi đổi mô hình mới, chạy kiểm định tháo cùm quý (`DC4.2`) cắt các câu ép bố cục thừa nhưng giữ nguyên `3` rào bất biến.

## 5. Kế Hoạch Kiểm Chứng Độc Lập (`DC2`) & Tiêu Chí Nghiệm Thu
- **Mẫu kiểm chuẩn:** `6` video quen thuộc + `4` chủ đề lạ bẫy dễ bịa thông tin.
- **Ngưỡng đạt (`MVQ`):** `>= 8/10` kịch bản giữ dùng không cần viết lại toàn bộ, `0` lỗi tự đăng nhầm.

## 6. Điểm Mù Giả Định & Bước Tiếp Theo
- Giả định đã có sẵn tệp mẫu `3` kịch bản hay nhất làm chuẩn giọng kênh; xác nhận ngân sách trần tối đa mỗi video trước khi cài công cụ sinh ảnh.
