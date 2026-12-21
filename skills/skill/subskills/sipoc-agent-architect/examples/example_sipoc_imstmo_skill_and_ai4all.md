# Ví dụ Minh họa `S-I-P-O-C-Im-St-Mo` (`Full` và `Compact`)

> **Mục đích:** Cung cấp hai bản thiết kế mẫu đối chứng hoàn chỉnh để `/skill` và `/ai4all` kiểm tra chất lượng khi tư vấn hoặc xây dựng quy trình AI Agent.

## 1. Ví dụ Chế độ `Full` — Hệ AI Kế toán Xử lý Hóa đơn 3 Chặng

### Bối cảnh bài toán
Doanh nghiệp nhận 200 hóa đơn PDF/ảnh mỗi tuần từ nhiều nhà cung cấp. Mục tiêu là bóc tách dữ liệu, đối soát công nợ hợp lệ và đẩy bút toán nháp vào sổ cái mà không sai một đồng nào.

### Bảng Kiến trúc 3 Chặng (`Full Mode`)

| Chặng | `S - I` (Nguồn & Đầu vào) | `P` (`Code / LLM / Human` & `Skip Human?`) | `O` (Định dạng & Ontology Key) | `C` (Đơn vị nhận) | `Im` (Tác động kỳ vọng) | `St` (Golden Eval / Kiểm định) | `Mo` (Lưu trữ & Theo dõi) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Chặng 1: Đọc & Chuẩn hóa Hóa đơn thô** | **S:** Email nhà cung cấp + Thư mục máy cục bộ (`Untrusted`). **I:** File PDF/ảnh hóa đơn, mã nhà cung cấp | **Code:** Tách trang PDF, kiểm tra trùng hash file. **LLM:** Trích xuất dòng hàng, ngày, MST thành JSON. **Human:** Chỉ xem khi OCR báo mờ. **Skip Human:** `Conditional-HOTL` (chỉ dừng nếu thiếu MST hoặc tổng tiền không khớp) | **Format:** JSON Schema cứng. **Keys:** `invoice_id`, `vendor_tax_id`, `line_items[]`, `extracted_total`, `confidence_score` | Chặng 2 (Bộ kiểm tra đối soát) | Rút ngắn thời gian nhập liệu từ 4 giờ/tuần xuống còn dưới 10 phút kiểm ngoại lệ | Bộ **50 hóa đơn Golden PDF** đã gán nhãn chuẩn; kiểm khớp 100% số tổng và MST | Lưu vào bảng `raw_invoices` trong SQLite; theo dõi tỷ lệ ca rơi vào hàng đợi ngoại lệ trên màn hình quản trị |
| **Chặng 2: Kiểm tra Thuế & Tính Toán Tất định** | **S:** Đầu ra JSON Chặng 1 + Bảng Hợp đồng & Danh mục thuế nội bộ (`Trusted`). **I:** `invoice_id`, `vendor_tax_id`, `line_items[]` | **Code:** Python tính lại toàn bộ `thành tiền = SL x Đơn giá`, đối chiếu công nợ, kiểm công thức VAT. **LLM:** Gắn mã tài khoản kế toán gợi ý theo mô tả hàng hóa. **Human:** Không tham gia bước tính. **Skip Human:** `Yes` (phần tính toán do code khóa cứng 100%) | **Format:** JSON + Bảng đối chiếu. **Keys:** `invoice_id`, `math_valid`, `suggested_gl_code`, `variance_amount`, `audit_flags[]` | Chặng 3 (Trạm Duyệt Kế toán trưởng) | Triệt tiêu 100% lỗi tính nhẩm của LLM (`hallucinated arithmetic`), phát hiện hóa đơn chênh lệch trước khi ghi sổ | Unit test `pytest` cho mọi công thức thuế + Golden Set 20 ca hóa đơn gài bẫy (sai VAT, trùng số hóa đơn) | Ghi kết quả vào bảng `invoice_validations`; đếm số hóa đơn bị gắn cờ `audit_flags` theo ngày |
| **Chặng 3: Phê duyệt & Đẩy Bút toán Sổ cái** | **S:** Kết quả Chặng 2 + Quyền phê duyệt Kế toán trưởng (`Trusted`). **I:** `invoice_id`, `suggested_gl_code`, `audit_flags[]` | **Code:** Gọi API ghi bút toán nháp vào phần mềm kế toán sau khi có chữ ký xác nhận. **LLM:** Tóm tắt 3 dòng lý do cần chú ý cho từng hóa đơn có cờ. **Human:** Bấm Duyệt/Từ chối chi. **Skip Human:** `No` (hành động liên quan tiền bạc và sổ sách chính thức) | **Format:** Ledger Transaction Record. **Keys:** `journal_entry_id`, `approved_by`, `posted_at`, `ledger_status` | Phần mềm Kế toán & Giám đốc Tài chính | Bảo đảm trách nhiệm giải trình 100%, không bao giờ tự ý ghi sổ hoặc chuyển tiền khi chưa duyệt | Kiểm thử quyền hạn (từ chối mọi lệnh ghi thiếu `approved_by`) + nhật ký đối chiếu cuối tháng | Lưu vết vĩnh viễn trong `approval_audit_log.jsonl` và dashboard trạng thái chi tiêu tuần |

---

## 2. Ví dụ Chế độ `Compact` — Một Skill Nhỏ Kiểm tra Liên kết & Chính tả Tài liệu

### Bối cảnh áp dụng
Skill đơn lẻ chạy cục bộ trước khi xuất bản một tệp Markdown mới, không sửa nội dung gốc và không gọi mạng ngoài.

### Hồ sơ `Compact` (Gộp `C / Im / St / Mo`, Giữ Tách Biệt `S-I`, `P`, `O`)

- **S - I (Nguồn & Đầu vào):**
  - *Nguồn:* Kho file Markdown cục bộ trên máy (`Trusted`).
  - *Input:* Đường dẫn file mục tiêu (`target_md_path`) và danh sách thư mục gốc dự án.
- **P (Xử lý & Phân vai):**
  - *Code:* Script Python quét mọi đường dẫn tương đối `[text](path)`, kiểm tra file đích có tồn tại trên đĩa và kiểm tra mã hóa UTF-8.
  - *LLM:* Đọc nhanh câu bị lỗi cấu trúc hoặc gợi ý câu sửa cho các tiêu đề vi phạm quy chuẩn.
  - *Human:* Không cần can thiệp ở bước quét phát hiện lỗi.
  - *Có thể skip role của Human không?:* `Yes` — bước đọc-only kiểm định cơ học an toàn hoàn toàn.
- **O (Đầu ra & Ontology Key):**
  - *Format:* JSON báo cáo + Exit Code (`0` hoặc `1`).
  - *Keys bắt buộc:* `checked_files_count`, `broken_links[]`, `encoding_errors[]`, `lint_status` (`PASS`/`FAIL`).
- **C · Im · St · Mo (Tiếp nhận · Tác động · Kiểm định · Theo dõi):**
  - *C:* Tác giả tài liệu hoặc Cổng xuất bản CI/CD.
  - *Im:* Loại bỏ 100% link gãy và lỗi font trước khi gộp vào kho chung.
  - *St:* Bộ test `pytest` gồm 3 file Markdown mẫu (1 file chuẩn, 1 file link gãy, 1 file lỗi ký tự).
  - *Mo:* Ghi kết quả lần chạy mới nhất vào log kiểm định Sprint (`audit_summary.json`).
