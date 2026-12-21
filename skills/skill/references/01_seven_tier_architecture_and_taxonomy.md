# Kiến Trúc 7 Cấp Nâng Cấp Lắp Ghép Phi Tuyến Tính & 3 Nhóm Vận Hành Cho `/skill` (`v5.0`)

> **Mục đích:** Chuẩn hóa **Cổng Chẩn Đoán Phi Tuyến Tính** để `/skill` (`skill`) chọn đúng mảnh ghép nâng cấp theo điểm nghẽn Đầu vào–Xử lý–Đầu ra (**IPO**) và mục tiêu đầu ra của người dùng, tách bạch **7 Cấp nâng cấp Xây dựng (*Build*, `1..7B`)** khỏi **3 Nhóm Hành Động Vận Hành (*Operate*: Kiểm thử, An toàn, Bảo trì)** theo [`SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4`] (`docs/framework/01_Specs/SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md`, **Nhóm 3 = `"Tự chủ và Ràng buộc"`**, tương thích `SKILL OS` tại `docs/framework/skill_os/`), và đánh dấu phần riêng của nền tảng qua nhãn **`[Antigravity Native]`**.
>
> **Chuẩn tên tiếng Anh 3 tầng (SSOT `ontology_seed.json` · 77/77 khối):** `8 Dimensions` (`Models↔Reasoning`..`Observability↔Learning`) + `35 MECE Blocks` (tách `D1.2 System Prompt` với `D1.3 Reasoning Config`, `D4.1 Tool Specs & Manuals` với `D4.2 Tool Gateway`, `D5.5 Loop & Step Limits`, `D6.1..D6.6`); `5 Disciplines` (`Discovery & Validation`..`Knowledge Curation & Training`) + `22` hoạt động `D1C.0..D5C.3`; và `5 Pillars` (`P1 Enterprise Workspace & Approval Hub`, `P2 Enterprise Data & Audit Backbone`, `P3 Inference Platform & AI FinOps`, `P4 Platform Engineering & Day-2 Ops`, `P5 Enterprise Security, Compliance & Adoption`) + `20` khối doanh nghiệp `P1.1..P5.4`.

---

## 1. Cổng Chẩn Đoán Phi Tuyến Tính 2 Trục (IPO + Mục Tiêu Đầu Ra)

Không ép nâng cấp theo cầu thang tuần tự `1 -> 7`. Trước khi tạo mới (`CREATE`) hoặc kiểm toán (`AUDIT`), trả lời đúng `3` câu hỏi phân nhánh độc lập:

1. **Tác động đầu ra & điểm nghẽn IPO:** Cần nâng cấp tri thức/định dạng bằng chữ trong khung chat (`Cấp 1` $\to$ `Khía cạnh 2–3`) hay cần AI chạm tệp tin, phần mềm và dữ liệu ngoài (`Khía cạnh 4` — có thể lắp trực tiếp bất cứ lúc nào)?
2. **Cách thức thực thi (hai nhánh song song, không cần bước trước cho bước sau — có thể đồng tồn `5 ∧ 6` khi Agent chạy ca định kỳ):**
   - *Tự chạy lặp cố định theo lịch/sự kiện:* dùng **`Khía cạnh 5`** (`--type workflow`) để tối ưu chi phí và tính ổn định.
   - *Tự chủ lập kế hoạch & xoay xở theo mục tiêu mở:* bật thẳng **`Khía cạnh 6`** (`--type agent`) trên nền `Khía cạnh 2–3` mà **không bắt buộc đi qua `Khía cạnh 5`**. Trường hợp Agent tự chủ cần chạy theo lịch định kỳ/cronjob (theo [`09_specialized_skill_pack_gates.md`](09_specialized_skill_pack_gates.md)) được phép **đồng tồn `Khía cạnh 5 ∧ 6`** (`cc.aspects` chứa cả `5` và `6`).
3. **Nhu cầu phối hợp đa vai trò:** Bài toán giữ gọn cho `1` nhân sự AI (`Khía cạnh 6`) hay chạm **Bộ lọc 3 Ngưỡng** cần chia vai/kiểm chéo ở **`Khía cạnh 7`**?

### 1.1. Khai Báo `cc.aspects` Chuẩn AAIF & Thoái Trào Mềm `cc.maturity_tier`
- **Cú pháp AAIF chuỗi CSV có dấu ngoặc kép:** Trong YAML `metadata:` của `SKILL.md`, khai báo `cc.aspects` bằng một chuỗi phẳng đặt trong dấu ngoặc kép (ví dụ: `cc.aspects: "2,3,4,6"`, `cc.aspects: "2,3,4,6,7A"`, `cc.aspects: "2,3,4,6,7B"`). Không dùng danh sách YAML nhiều dòng hay mảng `[...]` (bị từ chối dưới `--strict-v5`) để bảo đảm tương thích đặc tả AAIF (`agentskills.io`).
- **Tập mã hợp lệ & ràng buộc kết hợp:** Gồm `1`, `2`, `3`, `4`, `5`, `6`, `7`, `7A` (phối hợp tách vai kiểm chéo / fan-out) và `7B` (đội ngũ phòng ban thường trực / swarm). Không khai báo đồng thời `7A` và `7B`, **không khai báo dư thừa `"7"` cùng với `"7A"` hoặc `"7B"`**, và nhánh **`7B` bắt buộc đi kèm Khía cạnh `6`** (AI Agent tự chủ).
- **Thoái trào mềm (`soft deprecation`) cho `cc.maturity_tier`:** Trường `cc.maturity_tier` không còn là chuẩn mới; trình kiểm định vẫn hỗ trợ đọc ngược để giữ tương thích cho các gói hiện hành và chỉ phát cảnh báo `[Deprecated Metadata]` (không chặn lỗi dưới `--strict-v5`).

---

## 2. Đặc Tả 7 Cấp Nâng Cấp Lắp Ghép (`1..7B` Chuẩn Hóa)

### Cấp 1 (Mã `1`) — Chọn Model & Tối ưu Lệnh gốc (Không đóng gói)
- **Bản chất:** Hỏi đáp nguyên bản (`ChatGPT`, `Gemini`, `Claude Chat` hoặc phiên trống chưa nạp quy tắc).
- **Quy tắc cho `/skill` (Cổng Loại Trừ Cấp 1):** Trước khi đóng gói Skill, kiểm tra xem **3 đòn bẩy câu lệnh gốc** (nêu rõ kỳ vọng đầu ra, chuyển sang hỏi phản biện, gọi đúng **từ khóa kích hoạt tư duy** như *Steelman, First Principles, Pre-mortem, Systems Thinking*) có giải quyết gọn việc làm `1` lần (`run_once_*`) hay không. Dùng kết quả hỏi thẳng này làm mốc **đối chứng A/B** mọi kỹ năng tạo mới.

### Cấp 2 (Mã `2`) — Bối cảnh nền và Trí nhớ (3 Mảnh ghép Build)
- **Mảnh ghép 2.1 (Quy tắc thường trực 2 tầng):** Tầng toàn máy (`GEMINI.md` `[Antigravity Native]` / `~/.claude/CLAUDE.md`) tách với tầng dự án (`AGENTS.md` tối đa `8 KB`, trần tổng ngữ cảnh quy tắc `24 KB` / `20.000` token).
- **Mảnh ghép 2.2 (Hệ thống thư mục & Bản đồ chỉ đường):** `Index.md`, `README.md`, kho tra cứu FTS5/RAG theo nguyên tắc nạp tiệm tiến. Không đẻ Skill thừa nếu `Index.md` đã đủ cấp bối cảnh.
- **Mảnh ghép 2.3 (Trí nhớ dài hạn 3 ngăn):** `Memory.md <= 150` dòng cho kinh nghiệm chung toàn dự án (tách bạch khỏi `## Gotchas` riêng từng kỹ năng).

### Cấp 3 (Mã `3`) — Kỹ năng nghề và Chuẩn đầu ra (Cấp 3 thuần giao tiếp, 4 Mảnh ghép Build)
- **Mảnh ghép 3.1 (Cửa nhận diện 3 vế, 3 chế độ kích hoạt & Quản trị danh mục):** `SKILL.md` phải hợp lệ chuẩn `PyYAML` (bọc ngoặc kép `description` khi có `: `) và gói gọn `S.T.N.` (*Làm gì, Dùng khi nào, Không dùng khi nào* trong `<= 180` ký tự, Hub `<= 200`). **Cấm 4 lỗi làm mù lễ tân:** (1) thiếu vế dương hoặc vế âm, (2) tự lặp `/<tên-kỹ-nang>`, (3) nhồi mã nội bộ (`A-xx`, `education-domain-xx`) hay rò máy chủ/cổng mạng/tên khách hàng, (4) dùng trường `when_to_use` (đã loại bỏ khỏi chuẩn v5.0 vì Antigravity chỉ nạp `name` và `description` ở đầu phiên). Chọn đúng **3 chế độ kích hoạt theo rủi ro**: *tự động nạp* (việc lặp rủi ro thấp trong chat), *chỉ gọi thủ công hoặc đề xuất chờ duyệt* (việc nặng hay chạm tệp thật/kênh ngoài; ghi chú Claude Code có cờ tắt tự nạp còn Antigravity kiểm soát qua nhánh con/kho gốc hoặc điều kiện chờ duyệt), hoặc *chuyển sang Quy tắc thư mục `AGENTS.md` / `hooks.json`* (việc lặp chắc chắn tại một phân khu). Ở cấp danh mục, luôn giữ mặt tiền gọn bằng nhánh con và khóa **ranh giới loại trừ hai chiều** giữa các kỹ năng láng giềng.
- **Mảnh ghép 3.2 (Kho tri thức & Dữ liệu tĩnh mở đọc khi cần):** Tách **`references/`** (tài liệu quy trình đọc khi cần), **`assets/`** (bảng tra cứu, thuật ngữ tĩnh), và tối đa `1` cấp **`subskills/`**. Áp dụng ngưỡng tách tệp: nội dung hướng dẫn chi tiết **vượt `> 30` dòng** hoặc có **`>= 3` nhánh điều kiện** thì tách sang `references/`.
- **Mảnh ghép 3.3 (Khuôn mẫu chuẩn):** Bộ mẫu trong `templates/` + thứ tự đề mục bắt buộc + ít nhất `1` ví dụ hoàn chỉnh mẫu mực.
- **Mảnh ghép 3.4 (Sổ bẫy lỗi nghề `## Gotchas`):** Giới hạn `5–7` bẫy đặc thù theo khuôn 2 vế **`Tránh làm gì -> Làm đúng ra sao`** (vượt nửa trang tách sang `references/bay_loi.md`).
- **Quy tắc cho `/skill`:** Miễn cảnh báo thiếu `scripts/` khi `SKILL.md` thuần giao tiếp bằng lời (kể cả gói thuần văn bản **`3,7A`** điều phối `invoke_subagent` ở tầng prompt miễn không có Cấp `4–6`); cấm Regex cứng chấm chất lượng văn bản; với tác vụ chung 1 AI xử lý `<= 3` tiêu chí độc lập, còn khi tác vụ đánh giá/kiểm thử chạm `k = 3` tiêu chí mềm phải tách `<= 2` tiêu chí/lượt hoặc tách Subagent, và từ **`>= 4` tiêu chí đánh giá LLM đồng thời** bắt buộc tách sang nhiều Subagent.

### Cấp 4 (Mã `4`) — Công cụ và Hành động thực tế (2 Mảnh ghép Build + 13 Đồ nghề)
- **Mảnh ghép 4.1 (Quy hoạch theo 7 nhóm công năng & cắt nhiễu):** Tra cứu thông tin, đọc/ghi tệp & văn phòng, chạy lệnh tính toán/kiểm thử, thao tác trình duyệt, giao tiếp/đặt lịch, truy vấn dữ liệu bảng/kho, ghi nhớ dài hạn. Chỉ bật `2–3` nhóm đúng việc; **kiểm kê tắt bớt nhóm thừa** để giảm nhiễu chọn nhầm.
- **Mảnh ghép 4.2 (Data Locality — Phân vùng kết nối nội bộ vs mạng ngoài):** Dữ liệu trên ổ cứng xử lý tại máy qua `scripts/` và MCP **`Stdio`**; dịch vụ trực tuyến (`Gmail`, `Drive`...) nối qua MCP **`Streamable HTTP`** (`mcp_config.json` / `.mcp.json`); dùng chung cho đội ngũ đóng gói thành **`Plugin`**.

#### Phụ lục Kỹ thuật bắt buộc: Danh mục 13 Loại Đồ Nghề Kỹ Thuật
- **5 loại chạy cục bộ tại máy:** (1) Công cụ dòng lệnh CLI, (2) Kịch bản Python đóng gói sẵn `scripts/*.py`, (3) Hộp cát chạy mã động cho phân tích đột xuất, (4) Bộ khuôn mẫu kết xuất tệp động (phân biệt với mẫu văn bản tĩnh Cấp 3), (5) Chốt gác tự động `Hook` (`hooks.json` `[Antigravity Native]`).
- **6 cổng tương tác ngoài:** (6) Gọi mạng trực tiếp (`API`), (7) Dịch vụ dữ liệu sống qua giao thức `MCP`, (8) Cầu nối đăng nhập tài khoản dịch vụ (`Connector` chạy qua `MCP`, chọn tài khoản bằng `AGY_ACCOUNT` `[Antigravity Native]`), (9) Bộ tiếp nhận tín hiệu kích hoạt (`Webhook`), (10) Điều khiển trình duyệt cô lập (`[Antigravity Native]` đặc vụ `browser`), (11) Tìm kiếm tri thức chủ động.
- **2 cơ chế mở rộng & đóng gói trọn bộ:** (12) Giao thức kết nối liên trợ lý, (13) Hộp đóng gói cài đặt trọn bộ **`Plugin`** (`plugin.json` gói kỹ năng, quy tắc, đầu nối và chốt gác — **phân biệt rạch ròi với `Connector`** chỉ nối dữ liệu sống của tài khoản người dùng).
- **Phân biệt `Plugin` vs `Connector`:** `Connector` là cầu nối xác thực tài khoản dịch vụ để đọc/ghi dữ liệu sống (thường chạy qua `MCP`, chọn tài khoản bằng `AGY_ACCOUNT` `[Antigravity Native]`); còn `Plugin` là gói cài đặt phân phối trọn bộ (`plugin.json`) đóng gói kỹ năng, quy tắc, đầu nối và chốt gác để dùng chung cho đội ngũ.
- **Chuẩn gói bọc ứng dụng bên thứ ba (`App-Wrapper / Plugin`, `v5.2`):** Khi đóng gói kỹ năng điều khiển ứng dụng ngoài (Email, Zalo, Word/Excel, MCP...), tách `4` tầng (`Tầng 0` Hạ tầng/App đích · `Tầng 1` Core Engine · `Tầng 2A` Cửa mã nguồn `API/RPC/CLI/MCP/MCP App/Code Mode` · `Tầng 2B` Sổ tay Plugin dùng chung `N:1`, tách khỏi `Tầng 3` Tư duy nghề theo `G15`) và phân cấp mặt tiền thành các nhóm động từ theo ý định kèm `--help` 2 cấp (không rải phẳng hàng loạt lệnh rời) theo [`12_app_wrapper_and_plugin_architecture.md`](12_app_wrapper_and_plugin_architecture.md).

### Cấp 5 (Mã `5`) — Tự động hóa dây chuyền cố định (`--type workflow`, 3 Mảnh ghép Build)
- **Mảnh ghép 5.1 (3 cách khởi động nền):** Hẹn giờ định kỳ (**Scheduled Tasks** / `/automation`, bật giữ máy thức/chạy nền), đón sự kiện/`Webhook` (kèm xác thực nguồn & múi giờ), và tiến trình chạy ngầm không tương tác (`claude -p` / `agy -p`).
- **Mảnh ghép 5.2 (Chọn hạ tầng sát dữ liệu gốc & Model Selection):** Chọn 1 trong 4 hạ tầng (máy cá nhân/`Sidecar`, đám mây kiểm soát hạn mức, lai ghép, máy riêng tự chủ) sao cho sát tệp gốc, kết hợp phân tầng **`Model Selection`** (mô hình nhẹ cho lọc thô, mô hình mạnh cho tổng hợp).
- **Mảnh ghép 5.3 (Dây chuyền chia chặng qua bảng trung gian cột cứng):** Đóng gói tại `workflows/*.py` (`run_workflow` `[Antigravity Native]`); khóa phép tính/lọc vào `scripts/` (`--stage 1/2`), xuất bảng trung gian cố định cột để AI chỉ đọc bảng sạch tổng hợp, **cấm vừa nhẩm số vừa viết văn**. Không ép dựng Văn phòng Sống `5` hồ sơ.

### Cấp 6 (Mã `6`) — Tự chủ linh hoạt theo mục tiêu (`--type agent`, 3 Mảnh ghép Build)
- Xây dựng trên nền `Cấp 2–3` và **bắt buộc đi kèm `Khía cạnh 4` (`Cấp 4`) bất cứ khi nào Agent dùng công cụ, kịch bản `scripts/`, `CONNECTORS.md` hoặc lời gọi ngoài** (chỉ các Agent điều phối thuần lời nói không có công cụ cục bộ mới được khai báo `"2,3,6"` hoặc `"2,3,6,7A"`), bật trực tiếp mà **không cần `Cấp 5`** (trừ trường hợp chạy ca định kỳ `5 ∧ 6`), gắn với Văn phòng Sống `5` hồ sơ (`JD.md` chứa tầm nhìn/`OKR`/`KPI`, cá tính, `can_decide`/`must_escalate`, `Memory.md`, `ToDo.md`, `handoff.md`, `reports/`).
- **Mảnh ghép 6.1 (Lập kế hoạch mục tiêu & chuẩn hoàn thành trên đĩa):** Mở pha khảo sát qua `/plan` và `/goal`, chốt **chuẩn hoàn thành quan sát được trên ổ đĩa** trước khi sửa tệp.
- **Mảnh ghép 6.2 (Khung tự chủ 3 tầng):** Duyệt kế hoạch trước khi chạy $\to$ xoay trọn vòng *Quan sát – Hành động – Kiểm chứng* ở vùng an toàn $\to$ khóa cứng ranh giới thư mục và thao tác nhạy cảm bằng **`Settings` + `Hooks`**.
- **Mảnh ghép 6.3 (Hồ sơ bàn giao nối mạch phiên):** Chạy `/compact` khi phiên dài, đính kèm **Artifacts** và chốt `Ban_Giao_Phien.md` (`handoff.md`) `3` phần gọn (`<= 15` dòng) để ca sau bắt nhịp ngay.
- **Quy tắc cho `/skill`:** Chặn bệnh **"Agent giả danh" (*Fake Agent*)** — được định nghĩa chính xác là gói mang đủ vỏ Văn phòng Sống `5` tệp (hoặc gắn `cc.type: "agent"` / `cc.aspects` chứa `6`) nhưng thực thi thuần danh sách bước cố định của Cấp 5 mà không có mục tiêu mở hay quyền tự quyết lập kế hoạch (`can_decide`); đồng thời chặn `cc.type: "workflow"` mang `<office_gateway>` và `cc.type: "agent"` thiếu cấu trúc Văn phòng Sống.

### Cấp 7 (Mã `7`) — Phân vai và Phối hợp nhiều AI (Nhánh 7A vs 7B, 4 Mảnh ghép Build)
- **Bộ lọc 3 Ngưỡng kích hoạt:** Giữ gọn `1` AI ở Cấp 6; chỉ bật Cấp 7 (`7A`/`7B`) khi chạm **ít nhất 1/3 ngưỡng**: (i) quá tải nguồn độc lập vượt trần ngữ cảnh, (ii) xung đột vai trò cần tách người làm với người chấm độc lập (`>= 4` tiêu chí LLM — **Nhánh 7A**), hoặc (iii) tổ chức phòng ban lặp hằng ngày (**Nhánh 7B** đóng gói mỗi phòng ban thành `Plugin` quanh 1 hiến chương).
- **4 Mảnh ghép Build phối hợp:** (7.1) Chọn đúng mô hình **7A** (`run_workflow` `parallel()`, `/teamwork`) vs **7B** (`/swarm`, `Plugins` phòng ban); (7.2) Phiếu đặt việc JSON khuôn cứng chỉ truyền đường dẫn `@`, khóa trần trả bài `<= 30` dòng; (7.3) Kho ký ức chung `Bang_Trang_Thai_Chung.md` **khóa quyền ghi theo từng dòng**; (7.4) Kho nguồn chỉ-đọc + vùng làm việc cách ly (`workspace="share"`/`"branch"` / `git worktree`), **duy nhất người điều phối giữ quyền gộp bản cuối**.

---

## 3. Ba Nhóm Hành Động Vận Hành (Cắt Ngang Toàn Hệ Thống)

Tách hoàn toàn khỏi 7 Cấp nâng cấp Xây dựng để dùng độc lập ngay khi hệ thống chạm đúng rủi ro:
1. **Hành động 1 — Kiểm thử và Đánh giá (`skill-agent-auditor` & Hooks):** Khóa chặt biên `k = 3`: với đánh giá/kiểm thử giữ tiêu chí nhị phân (`<= 2` tiêu chí mềm/lượt; nếu gặp `k = 3` tiêu chí mềm bắt buộc chia nhỏ `<= 2` tiêu chí/lượt hoặc quạt sang Subagent từ `>= 4` theo Cấp 7), tập thử mù `60/40` kèm **đối chứng A/B Chọn Model & Hỏi đáp tối ưu lệnh gốc**, thử trên bản sao thật (`tmp_path` + `--dry-run`), kiểm chứng tươi mới độc lập gắn `Hooks`, cách ly phòng sạch hậu kiểm trích dẫn nguyên văn (`--verify-verdicts --tier1-report`), và **phễu nhiều cửa ngắt sớm (*fail-fast*)**.
2. **Hành động 2 — An toàn, Phân quyền và Giám sát:** Tách `3` ngăn riêng tư (có phép thử chạy sạch trên máy mới), hàng rào đồng bộ **3 lớp** (*`Settings`/`Hooks` Xanh–Vàng–Đỏ $\to$ thư mục đệm `Thu_Nghiem/`, `Cho_Duyet/`, `Backup/`, `Archive/` `0-Delete` $\to$ bất biến CLI `--dry-run`/`--force`/`manifest`/idempotency + `Nhat_Ky_Hanh_Dong.md`/`cli_telemetry.jsonl`*), **3 loại cầu chì** (cơ học hạ tầng, đổi hướng tối đa 3 lượt + trần `/goal`, luật dừng vòng tròn + 1 `Người chốt cuối`), và kỷ luật **chống lỗi im lặng** (cấm tự ước lượng/fallback số cũ + cảnh báo chủ động 3 ý). Xem chi tiết tại [`11_deterministic_cli_invariants_and_runtime_telemetry.md`](11_deterministic_cli_invariants_and_runtime_telemetry.md).
3. **Hành động 3 — Bảo trì, Làm sạch và Cải tiến (`skill-reflection --mode maintain`):** Vệ sinh ngữ cảnh 3 bên (`/compact`, thay quy tắc mâu thuẫn tại chỗ, dọn `[x]`/tệp mồ côi giữ trần `150` dòng / `8 KB`), chẩn đoán 5 bẫy tự chủ trước `/plan`, đúc kết bài học 2 luồng (tại chỗ vs `PROP-*` chờ duyệt nối `cli_telemetry.jsonl`), và nhịp giao ca/lưu trữ tuần.

---

## 4. Khả Chuyển Đa Nền Tảng (`[Antigravity Native]`)

- **Phần khả chuyển nguyên bản `100%`:** Kỹ năng **Khía cạnh 3 thuần tri thức** (`SKILL.md`, `references/`, `assets/`, `templates/`, `## Gotchas`), `AGENTS.md`, `Index.md`, Văn phòng Sống `5` tệp, cùng kịch bản Python chuẩn, REST API và giao thức `MCP` chạy thẳng sang `claude code`, `openclaw`, `hermes` hoặc `cursor` không cần viết lại.
- **Các thành phần `[Antigravity Native]` cần quy đổi:** `GEMINI.md` $\to$ `CLAUDE.md`; `invoke_subagent` / `run_workflow` $\to$ đặc vụ con `claude agent sdk` + `asyncio` (kèm `--emit-blind-prompts` / `--prompt-only`); `workspace="share"`/`"branch"` $\to$ `git worktree`; `hooks.json` / `Settings` $\to$ `.claude/settings.json`; `Sidecar` / `/automation` / `AGY_ACCOUNT` / `agy -p` $\to$ `Scheduled Tasks` / OS cron / keyring / `claude -p`.
