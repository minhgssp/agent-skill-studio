# Quy Chuẩn Thiết Kế - Build - Train Cho App-Wrapper và Plugin Skill (`v5.2.0`)

> **Mục đích:** Chuẩn hóa quy trình `5` bước **Design - Build - Train** cho mọi kỹ năng bọc ứng dụng bên thứ ba (Email, Zalo, Facebook, Word/Excel, AutoCAD, Linear, Google Stitch...) theo triết lý **"1 Lõi Bất Biến · 5 Cửa Giao Tiếp · 4 Tầng Tách Bạch (`0..3`) · 3 Cấp Mở Rộng · 2 Làn Train"** và Luật Đơn Chủ Sở Hữu **`G15`** ([`AAIF-BOK`](../../../docs/framework/README.md) — [`SPEC gốc`](../../../docs/framework/SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md)), hỗ trợ tùy chọn đóng gói `skillos_plugin.json` để lắp vào `SKILL OS` (`docs/framework/skill_os/`).

---

## 1. Bốn Bất Biến Kiến Trúc Trước Khi Thiết Kế

1. **Khai báo nhận diện (`Opt-In Gate`):** Gói thuộc nhóm này khai báo `cc.wrapper_type: "live-state" | "artifact-engine" | "app-wrapper"` trong `metadata:` của `SKILL.md` (hoặc liên kết tệp chuẩn này) để trình kiểm toán bật đúng bộ rà soát mà không gây báo lỗi giả cho kỹ năng tĩnh.
2. **Tách `4` tầng (`Tầng 0..3`) theo tốc độ thay đổi (`G15`):**
   - **Tầng 0 — Infrastructure / Target App:** Hạ tầng máy chủ, SQLite/container hoặc ứng dụng bên thứ ba cần điều khiển.
   - **Tầng 1 — Core Engine (`0`-token Code):** Chứa kết nối, state cache, mã hóa UTF-8 và **toàn bộ bất biến an toàn** (`--dry-run`, `0-Delete`, `Draft-Only`, `Whitelist`, `Idempotency`, `Audit Log`). Kiểm toán và `pytest` khóa tại đây.
   - **Tầng 2A — Code Interface Doors:** Cửa giao tiếp bằng mã nguồn mỏng đứng trên Tầng 1 (`CLI`, `MCP Server`, `MCP App ui://`, `Web UI`, `API/RPC`, `Code Mode`).
   - **Tầng 2B — App Operation Manual & Plugin Bundle (`D4.1 Tool Specs & Manuals`):** Sổ tay vận hành và cấu hình (`SKILL.md` + `references/` + `plugin.json`) gắn chặt Tầng 2A (`D4.2 Tool Gateway`), dùng chung `N:1` cho nhiều kỹ năng Tầng 3 để dịch ý định sang lệnh. Bộ **Tầng 1 + Tầng 2A + Tầng 2B** trên nền Tầng 0 tạo thành **App Connector / App Plugin**.
   - **Tầng 3 — Cognitive Domain Skill (`D3.2 Skill Playbooks`):** Tư duy nghề nghiệp thuần nhận thức, giọng văn, khung ra quyết định tách ra gói độc lập quyết định **làm gì và vì sao**; chỉ phát **Ý định nghề nghiệp**, không nhúng cứng tên cờ CLI hay cổng container vào Tầng 3.
3. **Phân cấp giao diện lệnh ACI theo ý định & nạp tiệm tiến:** Khám phá đủ `1:1` thao tác người dùng ở bước đầu; khi đóng giao diện AI thì gom nhóm phân cấp theo ý định (*Verb Families -> subcommands*) kèm `--help` 2 cấp và nạp tiệm tiến theo nhu cầu (`Progressive Disclosure`) theo vòng **`Observe -> Act/Stage (--dry-run) -> Verify`**, trả JSON chuẩn. Không rải phẳng hàng loạt lệnh rời vào ngữ cảnh ngay từ đầu, và cũng không ép số nhóm vào một giới hạn cứng phi thực tế.
4. **1 Lõi – Đa Cửa Giao Tiếp & Thang 3 Cấp Phức Tạp:**
   - **Chọn Cửa (Tầng 2A):** `API/RPC` (phần mềm/daemon gọi nhau) · `CLI` (mặc định cho AI có terminal) · `MCP` / `MCP App (ui://)` (AI chat/web hoặc cần OAuth + thẻ duyệt trực quan) · `Web UI` (người dùng duyệt/xem) · `Code Mode` (bọc trên SDK/MCP khi lặp nhiều bước hoặc dữ liệu lớn).
   - **Thang 3 Cấp:** Cấp 1 (`CLI/MCP` phân nhóm rõ ràng + nạp `--help` tiệm tiến) $\to$ Cấp 2 (`Code Mode` hoặc **Spec-Driven JSON Builder + Auto-Verify Gate**) $\to$ Cấp 3 (**Đặc vụ Phiên dịch / Quarantined Reader** trả `<= 30` dòng sạch — chỉ bật khi dữ liệu thô `> 32K`, dữ liệu ngoài rủi ro tiêm lệnh hoặc mặt tiền lệnh bị rải phẳng khó kiểm soát).

---

## 2. Quy Trình 5 Bước Design – Build – Train

1. **Bước 1 — Lập Ma trận Năng lực & Ngoại lệ (`Design`):** Điền đầy đủ [`CAPABILITY_EDGE_CASE_MATRIX_TEMPLATE.md`](../templates/CAPABILITY_EDGE_CASE_MATRIX_TEMPLATE.md) trước khi viết code: thao tác con người $\to$ rủi ro Xanh/Vàng/Đỏ $\to$ cây ngoại lệ $\to$ phân cấp thành các nhóm động từ theo ý định kèm `--help` 2 cấp.
2. **Bước 2 — Chọn Cửa & Phân nhánh Rủi ro (`Design` · Khóa `G15`):**
   - **Chuẩn gói `G15`:** Tách bạch **Tầng 2B (`D4.1 Tool Specs & Manuals`)** và **Tầng 2A (`D4.2 Tool Gateway`)** khỏi **Tầng 3 (`D3.2 Skill Playbooks`)** theo đồ thị [`AAIF-BOK`](../../../docs/framework/README.md).
   - **Nhánh `live-state`** (Email, Zalo, Facebook, Calendar, Linear): khóa `Stage-Before-Act` + sổ hoàn tác (`D6.5 Rollback Ledger & Quarantine`), `Draft-Only`, `Outbox`, chữ ký băm + proxy khóa (`D6.4 Policy Hooks & Secret Proxy`), `Whitelist`, `Idempotency` và xác minh trạng thái thật (`--live`).
   - **Nhánh `artifact-engine`** (Word, Excel, PDF, Slide, Stitch, CapCut): dùng **Mô hình Lai** — `CLI` cho `Observe / Convert / Verify` và **JSON Spec / `Code Mode` Sandbox gắn Auto-Verify Gate trong Lõi** cho khâu `Build` (`Build -> Recalculate/Render -> Formula & Vision Verify`).
3. **Bước 3 — Dựng Lõi `0`-Token & Tách Sạch Tầng 2A/2B/3 (`Build`):** Viết Lõi Python/SDK (Tầng 1) trước, mở đúng cửa Tầng 2A mặc định theo môi trường, giữ Sổ tay Tầng 2B thuần vận hành công cụ (`N:1`) và chuyển toàn bộ giọng văn/nghiệp vụ sang Tầng 3.
4. **Bước 4 — Train Làn 1 Cơ Học (`Train Engine`):** Biến Ma trận Năng lực & Ngoại lệ thành `scripts/tests/test_*.py` trên `tmp_path` (`0` mock giả, `pytest -p no:asyncio`) kèm ca âm tính (lỗi DOM, lỗi công thức, từ chối quyền `403`, `--dry-run`).
5. **Bước 5 — Train Làn 2 Tư Duy & Kiểm Toán (`Train Cognition & Audit`):** Quan sát chuyên gia thao tác thật (`D5C.1 Expert Shadowing & Task Progression`) $\to$ Kho bài mẫu chuẩn (**Exemplars**, `D5C.2 Data Cleaning & Example Curation`) $\to$ Chấm mù **`60/40`** tách người tạo khỏi người chấm (`D2C.1 Benchmark & QA Ownership` · `D2C.4 Blind & Adversarial Testing`) $\to$ Gom cụm `>= 3` lỗi thành `## Gotchas`, rồi chạy `audit_skill_or_agent.py --strict-v5 --require-tests` kiểm sạch `Flat Command Bloat` và `Layer Mixing`.
