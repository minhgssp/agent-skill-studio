# Khuôn Mẫu Ma Trận Năng Lực, Ngoại Lệ & Nén ACI (`App-Wrapper Skill`)

> **Bắt buộc lập trước khi viết mã `scripts/` hoặc cấu hình `MCP`** (xem quy trình đầy đủ tại [`12_app_wrapper_and_plugin_architecture.md`](../references/12_app_wrapper_and_plugin_architecture.md)).

## 1. Hồ Sơ Định Danh & Phân Nhánh
- **Tên gói:** `<ten-goi>` (`cc.wrapper_type: live-state | artifact-engine | app-wrapper`)
- **Ứng dụng đích:** `<Ten app / dich vu>`
- **Cửa giao tiếp chính (Tầng 2A):** `[ ] CLI` · `[ ] MCP` · `[ ] MCP App` · `[ ] Code Mode` · `[ ] API/RPC`
- **Cấp mở rộng ban đầu (Tiên đề 4):** `[ ] Cấp 1 (Nhóm phân cấp theo ý định + --help 2 cấp)` · `[ ] Cấp 2 (Lô lớn / Hybrid Spec)` · `[ ] Cấp 3 (Đặc vụ Phiên dịch có điều kiện)`

## 2. Ma Trận Năng Lực Con Người & Cây Ngoại Lệ (`1:1 Discovery`)

| Nhóm thao tác người dùng | Mức rủi ro (`Xanh/Vàng/Đỏ`) | Cây Edge Case thực địa | Bất biến khóa cứng ở Lõi Tầng 1 |
| :--- | :---: | :--- | :--- |
| `<VD: Đọc / Tìm kiếm>` | Xanh | `<Cache cũ, nội dung lạ tiêm lệnh>` | `<--live, gắn untrusted_content>` |
| `<VD: Tạo nháp / Dựng tệp>` | Vàng | `<Trùng lặp, lỗi công thức / UTF-8>` | `<--dry-run, SHA-256 dedup, Auto-Verify>` |
| `<VD: Gửi ra ngoài / Xóa>` | Đỏ | `<Gửi đúp, sai đích, mất dữ liệu>` | `<Draft-Only, Whitelist, 0-Delete>` |

## 3. Bảng Phân Cấp Giao Diện AI (Nhóm Động Từ Theo Ý Định + `--help` 2 Cấp)

| STT | Nhóm động từ (`Verb Family`) | Lệnh con (`--help` cấp 2) | Vai trò (`Observe / Stage / Act / Verify`) |
| :-: | :--- | :--- | :--- |
| 1 | `<inspect / inbox>` | `<sub1, sub2>` | `Observe` |
| 2 | `<draft / build>` | `<sub1, sub2>` | `Stage / Build + Auto-Verify` |
| 3 | `<send / publish>` | `<sub1 --dry-run>` | `Act` |
| 4 | `<audit / verify>` | `<sub1>` | `Verify` |

## 4. Ranh Giới Tách Tầng 3 (`G15` — Tư Duy Nghề Độc Lập)
- **Đặt tại App Connector / Plugin (Tầng 1–2A–2B):** Chỉ kết nối, cửa mã nguồn, cờ lệnh, xử lý lỗi và khóa an toàn (dùng chung `N:1`).
- **Tách ra Cognitive Domain Skill (Tầng 3):** `<Giọng văn / Tâm lý / Khung lập báo cáo / Chuẩn nội dung>` — quyết định làm gì/vì sao và giao tiếp với Tầng 2B/2A qua Ý định nghề nghiệp hoặc JSON Document Spec.

## 5. Kế Hoạch Train 2 Làn
- **Làn 1 Cơ học (`pytest` trên `tmp_path`):** `<Liệt kê ca dương tính + ca âm tính bắt buộc từ Mục 2>`
- **Làn 2 Tư duy (Phi tham số trước):** `<Nguồn Think-Aloud / Kho mẫu chuẩn / Bộ test mù 60-40>`
