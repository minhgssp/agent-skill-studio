# Bản Tư Vấn Kiến Trúc AI Agent Chuẩn `4x20 | 8-5-5`

## 1. Chốt Quy Mô, Bộ Lọc Không-AI & Kinh Tế Vòng Lặp
- **Hồ sơ quy mô áp dụng:** [Cá nhân `Solo` 1 người / Nhóm nhỏ `2–15` / Doanh nghiệp `>15`], lý do chọn theo Mục `3.7` `SPEC` gốc.
- **Kết quả Bộ lọc Không-AI (`DC1.1`):** [Phần nào giải bằng SQL/Code tất định, phần nào thực sự cần AI suy luận].
- **Dự toán Kinh tế Vòng lặp (`DC1.2`):** Ước lượng `10–20x` lượt gọi (`+30%` nếu đa tác nhân) so với ngưỡng giá trị mang lại và **Tiêu chí Dừng (`Kill Criteria`)**.

## 2. Bảng Bóc Tách Nghiệp Vụ Thành Chặng `S-I-P-O-C-Im-St-Mo`

> **Quy tắc trình bày (`sipoc-agent-architect`):** Dùng chế độ **`Full`** (đủ 8 trục) dưới đây cho hệ nhiều chặng/doanh nghiệp. Nếu chỉ tư vấn **1 skill đơn lẻ nhỏ**, có thể dùng mẫu **`Compact`** tại [`SIPOC_IMSTMO_STEP_TEMPLATE.md`](../../skill/subskills/sipoc-agent-architect/templates/SIPOC_IMSTMO_STEP_TEMPLATE.md) (gộp nhóm `C / Im / St / Mo`, vẫn bắt buộc tách riêng `S-I`, `P`, `O`).

| Chặng | `S - I` (Nguồn & Đầu vào) | `P` (`Code / LLM / Human` & `Skip Human?`) | `O` (Định dạng & Ontology Key) | `C` (Người/Hệ nhận) | `Im` (Kỳ vọng đo được) | `St` (Golden Eval / Test) | `Mo` (Lưu trữ & Theo dõi) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Chặng 1: `[Tên]` | **S:** `[User/Local/External + Tin cậy]` **I:** `[Dữ liệu vào]` | **Code:** `[...]` **LLM:** `[...]` **Human:** `[...]` **Skip Human:** `[No/HOTL/Yes]` | **Format:** `[JSON/MD]` **Keys:** `[key_1, key_2]` | `[Chặng 2 / User]` | `[Chỉ số thành công]` | `[Golden Cases / Script]` | `[SQLite/JSONL + View]` |

## 3. Khối `Building Blocks` Kỹ Thuật & Kỷ Luật Con Người Đề Xuất
- **Chiều Kỹ thuật (`8 Dimensions` Khóa 1):** Chỉ liệt kê các khối `Dx.y` (35 MECE Blocks theo tên tiếng Anh chuẩn trong `ontology_seed.json`, kèm hình thái `[...]` và góc 2 chiều `Builder ↔ Capability`), ghi rõ từng cặp sở hữu chuẩn theo Mục `3.6` (`G01..G15`).
- **Kỷ luật Con người đi kèm (`5 Disciplines` · 22 Hoạt động):** Nêu rõ hoạt động `D1C..D5C` theo tên tiếng Anh chuẩn Design Thinking / Product Dev (`Discovery & Validation`, `Testing & Evaluation`, `Risk Governance & Control`, `Maintenance & Simplification`, `Knowledge Curation & Training`; đặc biệt tách `DC2` khỏi `D8`).
- **Trụ cột Doanh nghiệp (`5 Pillars` Khóa 2 · 20 Khối DN — nếu cần):** Ghi rõ `ON` theo tên tiếng Anh chuẩn (`P1.1..P5.4` kèm `[Hình thái Kiến trúc]`) hoặc `SKIP` cho `Solo`.

## 4. Lộ Trình Xây Đắp Dần 4 Pha & 3 Rào Bất Biến
- **Pha 0 (Kiểm chứng trước khi xây):** [Bài test mô phỏng / 9–12 ca mẫu].
- **Pha 1 (Lõi chạy được trong 1–3 ngày + 3 Rào bất biến):** [Khối nền + 3 rào cấm tháo].
- **Pha 2 (Tự động hóa, UX kiểm soát & Cổng Eval `DC2`):** [Điều kiện chuyển pha bằng số liệu].
- **Pha 3 (Tự tiến hóa / Mở rộng Doanh nghiệp & Lịch tháo cùm quý):** [Danh sách thứ có thể tỉa khi đổi mô hình].

## 5. Kế Hoạch Kiểm Chứng Độc Lập (`DC2`) & Tiêu Chí Nghiệm Thu
- **Bộ mẫu kiểm chuẩn (`60/40` mù + câu bẫy):** [Cách tạo và người giữ cổng độc lập].
- **Chỉ số đạt (`MVQ`):** [Tỷ lệ đúng tối thiểu, giới hạn ảo giác/báo giả, trần chi phí/ca].

## 6. Điểm Mù Giả Định & Câu Hỏi Cần Chốt Tiếp
- Liệt kê các giả định chưa đủ dữ liệu và 1–3 quyết định người dùng cần xác nhận trước khi triển khai.
