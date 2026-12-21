# Mẫu Trình bày Thiết kế AI Agent theo `S-I-P-O-C-Im-St-Mo`

> **Hướng dẫn nhanh:** Chọn **Mẫu 0 (`IPO 3 trục`)** cho Pha 0 thăm dò ý tưởng; chọn **Mẫu B (`Compact`)** cho một skill đơn lẻ chạy thật; chọn **Mẫu A (`Full`)** cho hệ AI Agent nhiều chặng hoặc nghiệp vụ doanh nghiệp.

---

## Mẫu 0 — Pha 0 Thăm dò nhanh (`IPO 3 trục`)

```markdown
### Bài toán / Ý tưởng: [Tên tác vụ thăm dò]
- **I (Input):** [Dữ liệu thử nghiệm ban đầu đưa vào]
- **P (Process & Bộ lọc Không-AI):** [Script/SQL giải được không? Nếu cần AI thì dùng prompt/mô hình gì?]
- **O (Output & Quyết định đi tiếp):** [Kết quả thô trả ra và quyết định: Dừng / Dùng Code thuần / Lên Nấc Compact hoặc Full]
```

---

## Mẫu A — Chế độ `Full` (Tách đủ 8 trục cho từng chặng)

### 1. Bảng Tổng quan Chuỗi Chặng (`Full Mode`)

| Chặng | `S - I` (Nguồn & Đầu vào) | `P` (`Code / LLM / Human` & `Skip Human?`) | `O` (Định dạng & Ontology Key) | `C` (Người/Hệ nhận) | `Im` (Tác động kỳ vọng) | `St` (Golden Eval / Kiểm định) | `Mo` (Theo dõi & Lưu trữ) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Chặng 1:** `[Tên chặng]` | **S:** `[User/Local/External + Mức tin cậy]` **I:** `[Dữ liệu & trường đầu vào]` | **Code:** `[...]` **LLM:** `[...]` **Human:** `[...]` **Skip Human:** `[No / Conditional-HOTL / Yes]` | **Format:** `[JSON/MD/DB]` **Keys:** `[key_1, key_2]` | `[Chặng 2 / User / Script]` | `[Chỉ số thành công]` | `[Golden Dataset / Test]` | `[Nơi lưu DB/JSONL + Dashboard]` |

### 2. Hồ sơ Chi tiết Từng Chặng (Dùng khi triển khai code & skill)

```markdown
#### Chặng [N]: [Tên hành động chính]
- **S - I (Supplier & Input):**
  - *Nguồn:* [User / Local File/DB / External Web/API] — *Độ tin cậy:* [Trusted / Untrusted]
  - *Đầu vào:* [Liệt kê định dạng và các trường bắt buộc]
- **P (Process):**
  - *Cơ chế / Tư duy chính:* [Ví dụ: bóc tách 1->N, kiểm định tất định, phản biện đối lập]
  - *Script / Code đảm nhiệm:* [Tác vụ tính toán, validate, gọi API cố định]
  - *LLM đảm nhiệm:* [Tác vụ phân loại, tóm tắt, suy luận phi cấu trúc]
  - *Human đảm nhiệm:* [Tác vụ xác nhận mục tiêu hoặc chốt duyệt]
  - *Có thể skip role của Human không?:* [No / Conditional-HOTL / Yes — giải thích ngắn lý do]
  - *Xử lý khi lỗi (Fallback / Escalation):* [Thử lại, hạ cấp êm, quay lui chặng trước, hay dừng báo người khi thiếu khóa/sai ngưỡng]
- **O (Output & Ontology):**
  - *Định dạng:* [JSON / Markdown / SQLite row]
  - *Trường & Ontology Key bắt buộc:* `[key_id]`, `[status]`, `[payload]`, `[error_code/fallback_action]`
- **C (Customer):** [Ai hoặc bước nào tiêu thụ trực tiếp đầu ra ngay sau chặng này]
- **Im (Impact / Outcome):** [Thay đổi ngoài đời/quyết định sau khi C dùng O; không bịa %, nếu chưa đo ghi rõ Giả thuyết cần đo]
- **St (Standard Dataset & Verification):** [Khởi đầu gọn 3–5 ca mẫu thật + script/rubric kiểm định vật phẩm O]
- **Mo (Monitoring):** [Chỉ số theo dõi + file JSONL/Ledger tối giản; chỉ dựng DB/Dashboard khi thật sự cần]
```

---

## Mẫu B — Chế độ `Compact` (Cho 1 skill nhỏ đơn lẻ, gộp đuôi nhưng tách `S-I`, `P`, `O`)

```markdown
### Skill Nhỏ: [Tên Skill / Tác vụ đơn]
- **S - I (Nguồn & Đầu vào):**
  - *Nguồn:* [User / Local / External] (`Trusted` / `Untrusted`)
  - *Input:* [Mô tả ngắn dữ liệu đưa vào]
- **P (Xử lý & Phân vai):**
  - *Code:* [Phần tự động tất định] | *LLM:* [Phần suy luận] | *Human:* [Vai trò con người nếu có]
  - *Skip Human?:* `[No / Conditional-HOTL / Yes]` — [Điều kiện đi kèm]
- **O (Đầu ra & Ontology Key):**
  - *Format:* `[MD / JSON / Exit Code]` — *Keys bắt buộc:* `[key_1, key_2, verdict]`
- **C · Im · St · Mo (Tiếp nhận · Tác động · Kiểm định · Theo dõi):**
  - *C:* [Người/Bước nhận] · *Im:* [Kỳ vọng đo được] · *St:* [Test/Mẫu chuẩn đối chiếu] · *Mo:* [Nơi lưu log/status]
```
