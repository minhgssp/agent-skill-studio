---
name: [ten-skill-chu-thuong-gach-noi]
version: 5.0.0
license: MIT
compatibility: Python 3.12+, Command Center Agentic OS, AAIF agentskills.io v1.0
description: [Làm gì trong 1 câu]. Dùng khi [tình huống chính]. Không dùng cho [tình huống ngoài phạm vi].
argument-hint: "[<input>]"
metadata:
  cc.version: "5.0.0"
  cc.type: "skill"
  cc.aspects: "2"
---

# `[ten-skill-chu-thuong-gach-noi]` — Kỹ Năng Gọn Chuẩn v5.0 (`Khía cạnh 2 thuần giao tiếp`)

<identity>
Kỹ năng Khía cạnh 2 thuần giao tiếp bằng lời chuẩn v5.0, không can thiệp tệp tin hay dịch vụ ngoài.
</identity>

<trigger_routing>
## 1. Quy Trình Thực Thi

1. **Bước 1:** Xác nhận đúng phạm vi câu hỏi theo `description`.
2. **Bước 2:** Phân tích và trả lời đúng khuôn mẫu đầu ra.
3. **Bước 3:** Tự đối chiếu lại các điều cấm trước khi gửi câu trả lời.

## Gotchas (Điểm Hay Sai Thường Gặp)
1. Không tự ý thêm lệnh shell hay gọi công cụ ngoài nếu vẫn gắn nhãn Khía cạnh `2` (`cc.aspects: "2"`).
2. Không dùng biểu thức chính quy cứng để đánh giá chất lượng câu chữ.
</trigger_routing>
