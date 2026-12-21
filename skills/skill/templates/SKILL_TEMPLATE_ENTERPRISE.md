---
name: [ten-skill-chu-thuong-gach-noi]
version: 5.0.0
license: MIT
compatibility: Python 3.12+, Command Center Agentic OS, AAIF agentskills.io v1.0
description: [Làm gì]. Dùng khi [tình huống kích hoạt chính]. Không dùng cho [bẫy gần nghĩa hoặc hỏi đáp chung].
argument-hint: "[--dry-run] [--json]"
metadata:
  cc.version: "5.0.0"
  cc.type: "skill"
  cc.aspects: "2,3"
---

# `[ten-skill-chu-thuong-gach-noi]` — Bản Thiết Kế Chuẩn Enterprise (`v5.0.0`)

<identity>
Kỹ năng chuyên sâu chuẩn v5.0 & AAIF (`agentskills.io`). Nếu chỉ là Khía cạnh 2 thuần giao tiếp bằng lời, đặt `cc.aspects: "2"` và bỏ thư mục `scripts/`.
</identity>

<trigger_routing>
## 1. Điều Kiện Kích Hoạt & Nạp Tiệm Tiến

- **Kích hoạt khi:** [Nêu 3–5 tình huống tự nhiên].
- **Không kích hoạt khi:** [Nêu bẫy gần nghĩa hoặc việc chỉ làm `1` lần `run_once_*`].
- **Tài liệu chuyên sâu:** `references/01_domain_guidelines.md` · `references/02_anti_patterns_checklist.md` · `templates/output_template.md`.

## 2. Quy Trình Thực Thi Chuẩn Mực

1. **Bước 1 — Tiếp nhận & Kiểm tra đầu vào:** Xác thực dữ liệu qua CLI tất định (hỗ trợ `--dry-run`, `--json`, `--help`).
2. **Bước 2 — Xử lý nghiệp vụ:** Tra cứu `references/01_domain_guidelines.md`; tác vụ có `>= 4` tiêu chí đánh giá mềm tách sang nhiều đặc vụ con.
3. **Bước 3 — Kiểm định & Hoàn lại:** Khóa chống ghi đè (`--force` + sao lưu `0-Delete`) và chạy kiểm thử `tmp_path` (`pytest -p no:asyncio`).
4. **Bước 4 — Bàn giao theo khuôn mẫu:** Xuất đầu ra theo `templates/output_template.md`.

## Gotchas (Điểm Hay Sai Thường Gặp)
1. Không nhúng khóa bí mật, dữ liệu cá nhân hay đường dẫn ổ đĩa riêng vào `SKILL.md`.
2. Không dùng lời gọi tương tác `input()` trong `scripts/*.py`; mọi lỗi khi `--json` đều phải trả `error` + `error_hint`.
</trigger_routing>
