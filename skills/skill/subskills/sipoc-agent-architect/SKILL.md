---
name: sipoc-agent-architect
description: "Thiết kế quy trình AI Agent theo 8 trục S-I-P-O-C-Im-St-Mo. Dùng khi bóc tách từng chặng xử lý hoặc kiểm định skill. Không dùng đóng gói mã hay hỏi đáp 1 lần."
version: "5.2.0"
user-invocable: false
---

# Kiến trúc sư Thiết kế Chặng `S-I-P-O-C-Im-St-Mo` (`sipoc-agent-architect`)

<identity>
Sub-skill chuyên biệt dùng chung (Zero-Clone SSOT) cho `/skill` và `/ai4all`, tuân thủ chuẩn [`SPEC_SIPOC_IMSTMO_METHODOLOGY.md`](../../../../docs/framework/SPEC_SIPOC_IMSTMO_METHODOLOGY.md) & [`AAIF-BOK`](../../../../docs/framework/README.md) (tương thích schema `sipoc_steps` / `ontology_bindings` của `SKILL OS`), giúp phân rã mọi quy trình AI Agent thành từng chặng nhỏ có đầu vào minh bạch, phân vai rạch ròi giữa `Code / LLM / Human`, khóa chặt `Ontology` đầu ra, gắn chuẩn kiểm định (`St`) và điểm lưu theo dõi (`Mo`).
</identity>

<trigger_routing>
## 1. Quy tắc Chọn Nấc Trình bày (`3` Nấc: `Pha 0 IPO` / `Compact` / `Full`)

| Nấc / Chế độ | Khi nào áp dụng | Quy tắc cấu trúc bắt buộc |
| :--- | :--- | :--- |
| **Nấc 1: `Pha 0 - IPO 3 trục`** | Thăm dò ý tưởng nhanh, bài toán nháp/nhất thời, kiểm tra Bộ lọc Không-AI | Chỉ cần tách `Input`, `Process`, `Output` để chốt có cần Agent không |
| **Nấc 2: `Compact`** | Một skill nhỏ đơn lẻ đưa vào chạy thật (`1` bước độc lập, rủi ro thấp) | **CẤM gộp `S-I`, `P`, `O`**: tách riêng `S-I`, `P` (gồm `Can Skip Human?`), `O` (gồm `Ontology/Key`); gộp gọn `C / Im / St / Mo` ở cuối |
| **Nấc 3: `Full` (8 trục)** | Hệ AI Agent `>= 2` chặng, quy trình doanh nghiệp, hoặc có thao tác ghi/xóa/chi tiền/gửi ra ngoài | Tách đủ 8 trục `S-I`, `P`, `O`, `C`, `Im`, `St`, `Mo` + bắt buộc nêu xử lý luồng lỗi (`Fallback / Escalation`) |

## 2. Hợp đồng 8 Trục Bắt buộc

| Trục | Câu hỏi chẩn đoán phải trả lời rõ | Tiêu chí đạt chuẩn |
| :--- | :--- | :--- |
| **`S - I`** | Dữ liệu lấy từ đâu (User, máy cục bộ, hay thu thập bên ngoài) và đưa gì vào chặng này? | Ghi rõ nguồn (`Source`), mức tin cậy (`Trusted` / `Untrusted`) và cấu trúc đầu vào |
| **`P`** | Logic/tư duy chính là gì? Phần nào do **Script/Code**, phần nào do **LLM**, phần nào do **Human**? **Có thể skip role của Human không?** | Tách rõ 3 vai `Code / LLM / Human` và chốt đúng 1 nhãn: `No` / `Conditional-HOTL` / `Yes` |
| **`O`** | Agent/máy trả về gì? Định dạng nào, gồm những trường nào và **Ontology / Key** chuẩn là gì? | Chỉ rõ định dạng (`JSON/MD/DB`) + các khóa trường cố định để nối chặng sau |
| **`C`** | Ai là đơn vị trực tiếp nhận và sử dụng đầu ra này? | Định danh rõ người dùng, subagent, script cổng kiểm hay bảng điều khiển |
| **`Im`** | Tác động kỳ vọng là gì và đo thành công bằng tiêu chí nào? | Gắn 1 chỉ số hoặc điều kiện hoàn thành kiểm chứng được |
| **`St`** | Có bộ mẫu đáp án tham khảo (Golden Dataset), tiêu chuẩn chấm hoặc bài kiểm thử độc lập nào? | Nêu tên bộ dữ liệu chuẩn, rubric hoặc test kiểm tra chất lượng đầu ra |
| **`Mo`** | Theo dõi tiến độ/khối lượng/kết quả ra sao? Lưu cố định ở đâu và xem qua dashboard/DB nào? | Chỉ đích danh nơi lưu (`SQLite`, `JSONL`, `Ledger`, `Dashboard`) |

## 3. Quy trình Thiết kế 4 Bước & Kho Tài liệu Gắn kèm

1. **Chốt chế độ & ranh giới chặng:** Xác định chọn `Full` hay `Compact`, chia quy trình thành từng chặng nhỏ sao cho mỗi chặng có đúng 1 trách nhiệm tạo đầu ra chính.
2. **Đọc sổ tay phương pháp:** Áp dụng phép thử `Can Skip Human?`, chuẩn hóa nguồn `S`, khóa công thức `Code vs LLM` và ánh xạ `8-5-5` tại [`references/01_sipoc_imstmo_methodology.md`](references/01_sipoc_imstmo_methodology.md).
3. **Điền đúng mẫu chuẩn:** Dùng khung có sẵn trong [`templates/SIPOC_IMSTMO_STEP_TEMPLATE.md`](templates/SIPOC_IMSTMO_STEP_TEMPLATE.md) để xuất bảng hoặc hồ sơ từng chặng.
4. **Đối chiếu ví dụ mẫu:** Kiểm tra lại độ chặt của `Ontology Key`, `St` và `Mo` bằng cách đối chiếu với [`examples/example_sipoc_imstmo_skill_and_ai4all.md`](examples/example_sipoc_imstmo_skill_and_ai4all.md).
</trigger_routing>

<tools_and_gotchas>
## Gotchas
- **Không bao giờ gộp `S-I`, `P`, `O`:** Dù chọn `Compact`, ba cột trụ `Input - Process - Output` phải luôn đứng tách biệt; ở `Full`, trục `P` và `O` phải nêu rõ **luồng lỗi (`Fallback / Escalation`)** khi thiếu dữ kiện hoặc kiểm chứng trượt.
- **Bắt buộc trả lời `Có thể skip role của Human không`:** Nếu chọn `Yes` hoặc `Conditional-HOTL`, phải nêu điều kiện kích hoạt hoặc rào chắn tự động thay thế; nếu `No`, phải chỉ rõ điểm dừng phê duyệt.
- **Chống hình thức ở `Im / St / Mo`:** Ở `Im`, chỉ đo bằng quyết định đổi hoặc thời gian/lỗi thật (cấm bịa `%`, thiếu số liệu thì ghi giả thuyết). Ở `St`, bắt đầu tinh gọn với `3–5` ca mẫu thật. Ở `Mo`, ưu tiên file phẳng/`JSONL`, chỉ dựng DB/Dashboard khi đủ tần suất hoặc nhiều người dùng.
- **Tách rạch ròi `O` – `St` – `Im` theo thời điểm:** `O` là vật phẩm máy nhả ra ngay khi xong bước; `St` là chuẩn/mẫu chấm vật phẩm `O` đúng hay sai; `Im` là thay đổi ngoài đời sau khi bên nhận `C` dùng `O`.
</tools_and_gotchas>
