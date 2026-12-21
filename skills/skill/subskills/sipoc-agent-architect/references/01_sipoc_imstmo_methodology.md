# Sổ tay Phương pháp Luận `S-I-P-O-C-Im-St-Mo` cho Kiến trúc AI Agent

> **Mục tiêu:** Chuẩn hóa cách bóc tách, thiết kế và tự kiểm định từng bước hoạt động của AI Agent thành một đơn vị kiến trúc khép kín, đo được, kiểm thử được và giám sát được.

## 1. Giải phẫu Chi tiết 8 Trục

### 1.1. Trục `S - I` (Supplier và Input)

- **Phân loại 3 nguồn `Supplier`:**
  1. **User-Supplied (Người dùng nhập trực tiếp):** Prompt, file đính kèm, cấu hình mục tiêu. Rủi ro chính là thiếu bối cảnh hoặc mơ hồ.
  2. **Local System (Có sẵn trên máy/hạ tầng nội bộ):** File cấu hình (`AGENTS.md`, `SKILL.md`), kho tri thức nội bộ, cơ sở dữ liệu SQLite/Postgres, biến môi trường. Mức tin cậy: `Trusted`.
  3. **External Collection (Thu thập từ bên ngoài):** Web scraping, email khách hàng, API bên thứ ba, tài liệu đối tác gửi tới. Mức tin cậy: `Untrusted` (luôn xem là dữ liệu thô cần làm sạch, **cấm** coi là lệnh điều khiển).
- **Khai báo `Input`:** Ghi rõ định dạng (`text`, `PDF`, `JSON`, `SQLite row`) và danh sách trường đầu vào bắt buộc phải có trước khi chặng chạy.

### 1.2. Trục `P` (Process - Phân vai `Code / LLM / Human` & `Can Skip Human?`)

- **Phân tách 3 bộ phận thực thi trong cùng 1 chặng:**
  - **Script / Code (Tất định 100%):** Parsing định dạng, cộng trừ tài chính, validate schema, kiểm tra phân quyền, ghi vào DB, chạy linter/regex cấu trúc.
  - **LLM (Suy luận xác suất):** Đọc hiểu ngữ cảnh phi cấu trúc, phân loại ý định, tóm tắt, lập luận phương án, đối chiếu ngữ nghĩa, sinh bản nháp.
  - **Human (Phán quyết giá trị & Trách nhiệm):** Chốt mục tiêu, giải quyết ca mơ hồ vượt ngưỡng tin cậy, phê duyệt thao tác có tác động không thể hoàn tác.
- **Xử lý luồng lỗi (`Failure / Fallback Path` — Bắt buộc ở chế độ `Full`):** Nêu rõ bước phản ứng khi dữ liệu vào lỗi, thiếu trường khóa, hoặc kiểm tra độ tin cậy trượt: thử lại có giới hạn (`retry`), chuyển đường dự phòng hạ cấp êm (`fallback`), quay lại chặng trước, hay dừng chờ người xử lý (`escalation`).
- **Phép thử bắt buộc `Có thể skip role của Human ở bước này không?`:**

| Nhãn | Điều kiện áp dụng | Yêu cầu đi kèm |
| :--- | :--- | :--- |
| **`No` (Bắt buộc HITL)** | Thao tác ghi/xóa dữ liệu sản xuất, chuyển tiền, gửi email/bài đăng ra ngoài, thay đổi hiến chương/SOP, hoặc đầu vào quá mơ hồ | Phải thiết kế điểm dừng (`Interrupt / Approval Gate`) và giao diện duyệt nhanh |
| **`Conditional-HOTL`** | Chặng phân tích/soạn thảo nháp hoặc tự sửa lỗi cấp thấp trong sandbox có rào chắn kiểm thử phía sau | Chạy tự động khi đạt ngưỡng tin cậy; tự động dừng hỏi người khi thiếu trường khóa hoặc gặp ngoại lệ |
| **`Yes` (Tự động hoàn toàn)** | Chặng đọc-only, tính toán tất định bằng code, kiểm định cơ học (`lint`, `schema check`), hoặc ghi log phụ trợ | Phải gắn tối thiểu 1 kiểm tra tự động ở trục `St` để bảo đảm không sai âm thầm |

### 1.3. Trục `O` (Output và Ontology / Key Schema)

- Không mô tả đầu ra kiểu chung chung ("trả về kết quả phân tích"). Mọi chặng phải khai báo đủ:
  1. **Định dạng vật lý:** Markdown chuẩn mẫu, JSON strict schema, file CSV/SQLite row, hoặc Exit Code.
  2. **Các trường dữ liệu chính (`Fields`):** Liệt kê tên biến/cột cụ thể.
  3. **Ontology / Key cố định:** Định danh bộ từ khóa khóa chặt ý nghĩa giữa chặng `N` và chặng `N+1` (ví dụ: `step_id`, `can_skip_human`, `verdict_status`, `block_ids[]`, `confidence_tier`).
  4. **Tín hiệu lỗi đầu ra (cho chế độ `Full`):** Bổ sung trường trạng thái lỗi hoặc cờ chuyển hướng (`error_code`, `fallback_action`, `escalation_reason`) để chặng sau hoặc người vận hành không phải đoán mò khi thất bại.

### 1.4. Trục `C` (Customer)

- Chỉ rõ **ai là người tiêu thụ trực tiếp** sản phẩm của chặng:
  - Con người (CEO, Kế toán trưởng, Người học, Lập trình viên).
  - Chặng/Subagent kế tiếp (nêu rõ tên chặng nhận `Ontology Key` này).
  - Hệ thống cơ học (Script kiểm định, Cổng xuất bản, Dashboard).

### 1.5. Trục `Im` (Impact / Outcome)

- Trả lời: *Nếu chặng này chạy đúng, nỗi đau nào biến mất và giá trị nào được tạo ra?*
- Gắn tiêu chí đo cụ thể (ví dụ: giảm thời gian đối soát từ 30 phút xuống 2 phút; chặn 100% lỗi sai công thức trước khi xuất hóa đơn; độ phủ ánh xạ đạt 100%).

### 1.6. Trục `St` (Standard Dataset / Verification / Evaluation)

- Phân tách 3 tầng đánh giá chất lượng đầu ra:
  1. **Golden Dataset (`Standard Dataset`):** Bộ `N` mẫu đầu vào kèm đáp án tham chiếu chuẩn (ví dụ: 10 hóa đơn mẫu đã đối soát, hoặc bộ `evals/*.json` trigger test).
  2. **Kiểm chứng cơ học (`Deterministic Check`):** Schema validator, `lint_skill_package.py`, `pytest`, kiểm tra cân bằng kế toán (`Nợ = Có`).
  3. **Chấm chéo độc lập (`Independent Eval`):** Subagent thẩm định mù hoặc Human review ngẫu nhiên theo rubric chấm điểm.

### 1.7. Trục `Mo` (Monitoring)

- Phải trả lời được 3 câu hỏi vận hành:
  1. **Theo dõi chỉ số gì?** Số lượt chạy, tỷ lệ lỗi/VETO, độ trễ, token/chi phí, tỷ lệ Human phải sửa lại tay (`Override Rate`).
  2. **Lưu cố định ở đâu (`Persistent Sink`)?** Đường dẫn thật tới SQLite DB, file `.jsonl`, bảng `LESSON_EFFECTIVENESS_LEDGER.md`, hoặc nhật ký Sprint.
  3. **Xem trên công cụ nào (`Dashboard / View`)?** Giao diện web quản trị, bảng tổng hợp CLI, hoặc báo cáo định kỳ.

## 2. Phân tầng 3 Nấc, Phép thử `O – St – Im` & Luật Chống Hình thức

### 2.1. Lộ trình 3 Nấc Theo Độ Chín (`IPO` -> `Compact` -> `Full`)

| Nấc | Bối cảnh áp dụng | Yêu cầu cấu trúc |
| :--- | :--- | :--- |
| **Nấc 1: `Pha 0 - IPO 3 trục`** | Thăm dò ý tưởng, kiểm chứng Bộ lọc Không-AI, bài toán nháp/nhất thời | Chỉ cần tách `Input -> Process -> Output` để kiểm tra tính khả thi trước khi đầu tư `St/Mo` |
| **Nấc 2: `Compact`** | Một skill đơn lẻ nhỏ đưa vào chạy thật (`1` bước độc lập, rủi ro thấp) | **Cấm gộp `S-I`, `P`, `O`**: tách riêng `S-I`, `P` (gồm `Can Skip Human?`), `O` (gồm `Ontology/Key`); gộp gọn `C · Im · St · Mo` |
| **Nấc 3: `Full` (8 trục)** | Hệ AI Agent `>= 2` chặng nối tiếp, đa tác nhân, có dữ liệu ngoài `Untrusted` hoặc thao tác ghi/chi tiền/gửi ra ngoài | Mở đủ 8 trục cho từng chặng + bắt buộc có dòng **Luồng lỗi (`Fallback / Escalation`)** ở `P` và `O` |

### 2.2. Phép thử 3 Câu hỏi Tách Dứt điểm `O` – `St` – `Im` (Chống Lặp ý)

Để không viết trùng lặp giữa đầu ra, tiêu chuẩn chấm và giá trị mang lại, luôn khóa bằng **mốc thời điểm**:
1. **`O` (Ngay khi máy vừa chạy xong bước này):** Vật phẩm cụ thể nào được tạo ra, định dạng gì, gồm trường khóa nào?
2. **`St` (Đem vật phẩm `O` đi chấm độc lập):** So vật phẩm `O` đó với bộ mẫu đáp án hoặc kiểm định nào để kết luận đúng hay sai?
3. **`Im` (Sau khi bên nhận `C` sử dụng vật phẩm `O`):** Quyết định công việc, thời gian xử lý hoặc tỷ lệ sai sót ngoài đời thay đổi ra sao?

### 2.3. Luật Chống Hình thức hóa cho `Im`, `St`, `Mo`

- **Chống bịa số ở `Im`:** Chỉ ghi tác động đo được bằng quyết định thay đổi (`Decision Delta`), thời gian hoặc số lỗi thật giảm xuống; tuyệt đối không tự bịa con số phần trăm (ví dụ "tăng 30% năng suất"). Nếu chưa có dữ liệu đo, ghi thẳng `[Giả thuyết cần đo: ...]`.
- **Chống phình to ở `St`:** Ở giai đoạn đầu không vẽ bộ hàng trăm ca test bất khả thi; chỉ cần khởi động bằng **`3–5` ca mẫu thật** (gồm ca chuẩn + ca bẫy) và mở rộng dần khi phát sinh lỗi mới.
- **Chống vẽ thừa ở `Mo`:** Ưu tiên lưu trữ tối giản bằng file phẳng/`JSONL`/sổ cái Markdown sẵn có; chỉ dựng Database hoặc Dashboard chuyên biệt khi tần suất chạy cao hoặc có nhiều người cùng theo dõi.

## 3. Ánh xạ `S-I-P-O-C-Im-St-Mo` vào [`AAIF-BOK`](../../../../../docs/framework/README.md) & `SKILL OS`

> Đối chiếu chi tiết tại [`SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md`](../../../../../docs/framework/SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md) (Nhóm 3 = `"Tự chủ và Ràng buộc"`, `15` luật `G01..G15`); mỗi chặng bóc tách có thể xuất thành `sipoc_steps` & `ontology_bindings` trong `skillos_plugin.json` (`docs/framework/skill_os/`).

| Trục | Khối `8-5-5` (`D1..D8` Kỹ thuật · `DC1..DC5` Kỷ luật · `P1..P5` Doanh nghiệp) | Cấp Nâng Cấp (`1..7B`) | Khối xây (`Building Blocks`) thường lắp thêm |
| :--- | :--- | :--- | :--- |
| **`S - I`** | `D1` (Chọn Model & Tối ưu Lệnh gốc), `D2` (Ngữ cảnh, Tri thức & Trí nhớ), `D4` (Công cụ lấy dữ liệu), `D6.1` (Tường lửa ngữ cảnh); DN: `P2` (Xương sống Dữ liệu & ACL) | `Cấp 1–2, 4` | Bộ nạp từng lớp (`Progressive Disclosure`), tiền xử lý làm sạch đầu vào, quyền đọc tối thiểu |
| **`P`** | `D3` (Cẩm nang nghề `D3.2`), `D4` (Thực thi Mã/Hộp cát), `D5` (Vòng chạy cố định/tự chủ/đa tác nhân), `D6` (Rào chắn & Hooks), `D7.4` (Thẻ duyệt); DN: `P3` (Hạ tầng & Gateway), `P5` (Quản trị & RACI) | `Cấp 3–7` (`Cấp 5` luồng cố định, `Cấp 6` tự chủ, `Cấp 7A/7B` đa tác nhân) | Hợp đồng chia việc `Code vs LLM`, rào chắn tất định ngoài prompt, trạm phê duyệt `HITL/HOTL` |
| **`O`** | `D3.3–D3.4` (Output Schema & Trích dẫn/Từ chối), `D5.4` (Bàn giao `File-Path-Only`), `D6.2` (Lọc đầu ra) | `Cấp 3, 7` (`7A`/`7B` bàn giao giữa các nhánh) | Schema JSON/YAML cứng, Ontology định danh, bản bàn giao chuẩn `File-Path-Only` |
| **`C`** | `D7` (Giao diện Người AI & Kiểm soát Chung), `D5.4` (Hợp đồng liên tác nhân); DN: `P1` (Trải nghiệm Con người & Trạm Duyệt) | `Cấp 6–7` (`7A`/`7B` truyền tin giữa các subagent/phòng ban) | Giao diện duyệt nhanh cho người, hợp đồng truyền tin giữa các subagent |
| **`Im`** | `DC1` (Đóng khung Bài toán & Giá trị) | `Cấp 1` (Đối chứng Không-AI & Giá trị đầu ra) | Ma trận giá trị `ROI`, bản đồ nỗi đau `1->N` |
| **`St`** | `DC2` (Kiểm thử Độc lập) + `D8` (Quan sát Lõi & Tự tiến hóa — tách khỏi `DC2`); DN: `P4` (Phát hành, CI/CD & EvalOps) | `Nhóm Vận hành 1` (Kiểm thử Độc lập) + `Cấp 7A` (chấm chéo) | Bộ Golden Cases, script kiểm chứng, đặc vụ chấm chéo mù |
| **`Mo`** | `DC3` (Giám sát Rủi ro), `DC4` (Bảo trì & Tháo cùm), `DC5` (Dạy Máy) + `D8.1–D8.2` (Telemetry & Drift); DN: `P1` Trạm duyệt · `P2` WORM · `P3` FinOps · `P4` OTel · `P5` Sổ Rủi ro | `Nhóm Vận hành 2 & 3` (An toàn, Giám sát & Bảo trì) | Sổ cái DB/JSONL, bảng theo dõi Quota/Chi phí/Lỗi, sổ bẫy lỗi cập nhật định kỳ |
