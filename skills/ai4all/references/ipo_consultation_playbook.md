# Sổ Tay Bóc Tách Nghiệp Vụ Thành Chặng IPO & Lắp Khối Xây Dựng

> Tệp này chỉ chứa **quy trình nghiệp vụ tư vấn**. **Tài liệu tham chiếu số 1** về danh mục toàn bộ nguyên lý, khối chức năng, kỷ luật, trụ cột, mô hình `8` yếu tố và quy trình `6` giai đoạn bằng ngôn ngữ trực tiếp đặt tại [`00_DANH_MUC_CAU_TRUC_LY_THUYET_TRUC_TIEP.md`](../../../docs/framework/00_DANH_MUC_CAU_TRUC_LY_THUYET_TRUC_TIEP.md). Mọi chi tiết kỹ thuật (`D1..D8`), kỷ luật (`DC1..DC5`), trụ cột (`P1..P5`), `15` luật đơn chủ sở hữu (`G01..G15`) và bảng `81` lá tháo cùm tra cứu trực tiếp tại [`SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md`](../../../docs/framework/SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md) (Mục `3.1–3.7`), còn bảng tra cứu ngược từ triệu chứng thực tế sang `77` khối tra tại [`PAIN_TO_BLOCK_1_TO_N_DIAGNOSTIC_MATRIX_V2_2.md`](../../../docs/framework/PAIN_TO_BLOCK_1_TO_N_DIAGNOSTIC_MATRIX_V2_2.md).
>
> **Quy ước gọi tên trong giao tiếp & đào tạo (`/ai4all`):** Luôn gọi thống nhất là **Hệ 7 cấp độ (`Cấp độ 1` đến `Cấp độ 7`)**, **không dùng cách gọi bậc khởi điểm cũ (dưới Cấp 1)** (*Cấp độ 1*: Hỏi đáp nguyên bản · *Cấp độ 2*: Ngữ cảnh nền & Trí nhớ dài hạn · *Cấp độ 3*: Kỹ năng chuyên môn & Chuẩn đầu ra · *Cấp độ 4*: Công cụ thao tác & Kết nối hệ thống · *Cấp độ 5*: Tự động hóa quy trình cố định · *Cấp độ 6*: Tự chủ lập kế hoạch theo mục tiêu · *Cấp độ 7*: Phân vai & Phối hợp nhiều trợ lý).

## Bước 0 — Khóa Nhanh Quy Mô & Bộ Lọc Không-AI (Tối đa 3 câu hỏi mở)

Khi người dùng nêu bài toán còn thiếu ngữ cảnh, hỏi gọn tối đa 3 câu trước khi vẽ kiến trúc:
1. **Ai dùng & bao nhiêu người vận hành?** Chọn 1 trong 3 hồ sơ ở `SPEC` Mục `3.7`: **Cá nhân `Solo` (`1` người)** · **Nhóm nhỏ (`2–15` người)** · **Doanh nghiệp (`> 15` người / đa phòng ban)**.
2. **Nếu AI làm sai 1 ca thì hậu quả là gì và ai chịu?** Phân biệt rõ ca đọc-nháp (dễ sửa) với ca ghi thật/gửi ngoài/chi tiền (vùng nổ cao).
3. **Hiện tại đang vướng ở đâu nhất?** Chưa biết bắt đầu, hay hệ thống có sẵn bị chậm / tốn tiền / sai ngầm / khó kiểm soát?

- **Kiểm tra Bộ lọc Không-AI (`DC1.1`):** Nếu quy trình đầu vào cố định, quy tắc rẽ nhánh hoàn toàn tất định, không cần hiểu ngữ nghĩa tự nhiên và script/SQL/Excel công thức giải quyết gọn $\to$ **khuyên thẳng KHÔNG dùng AI Agent** ở chặng đó.
- **Tính nhanh Kinh tế Vòng lặp (`DC1.2`):** Luôn nhắc khách hàng lấy chi phí 1 lượt mô hình $\times$ `10–20` lần cho vòng thử-sửa (`+30%` nếu tách nhiều tác nhân phối hợp) trước khi duyệt xây.

---

## Bước 1 — Bóc Tách Nghiệp Vụ Thành Chuỗi Chặng `S-I-P-O-C-Im-St-Mo`

Mọi quy trình cần triển khai đều áp dụng phân tầng **3 nấc** theo chuẩn [`sipoc-agent-architect`](../../skill/subskills/sipoc-agent-architect/SKILL.md): dùng **`Pha 0 - IPO 3 trục`** khi đang thăm dò ý tưởng nhanh; nâng lên **`Compact`** khi thiết kế **1 skill đơn lẻ nhỏ** chạy thật (gộp `C / Im / St / Mo` nhưng **bắt buộc** tách riêng `S-I`, `P` và `O`); và mở đủ **`Full` (8 trục)** cho hệ **2 đến 6 chặng nối tiếp**, quy trình doanh nghiệp hoặc có thao tác rủi ro cao (bắt buộc ghi rõ **luồng lỗi `Fallback / Escalation`** ở `P` và `O`, tuân thủ luật chống hình thức cho `Im / St / Mo` và phép thử tách mốc thời điểm `O – St – Im`). Với từng chặng `Full`, soi qua 8 trục:

| Trục Chặng | Câu hỏi Bóc tách Cốt lõi | Tín hiệu Quyết định Kiến trúc (`4x20 \| 8-5-5`) |
| :--- | :--- | :--- |
| **`S - I`** (`Supplier & Input`) | Dữ liệu lấy từ đâu (User, máy cục bộ, hay thu thập bên ngoài)? Mức tin cậy (`Trusted`/`Untrusted`) và định dạng trường đầu vào là gì? | Nếu đọc nguồn ngoài không tin cậy $\to$ bật thứ bậc lệnh & tường lửa (`D2.1`, `D6.1`). Nếu cần nhớ xuyên phiên hoặc tra kho lớn $\to$ `D2.2–D2.4`. |
| **`P`** (`Process`) | Logic/tư duy chính là gì? Phần nào do **Script/Code**, **LLM**, **Human**? **Có thể skip role của Human ở bước này không** (`No`/`Conditional-HOTL`/`Yes`)? | Phân vai cho mã và rào giới hạn (`P02`, `P08`, `D3.3`, `D4.4`); gác cổng tiền rẻ trước bước đắt (`D5.5`, vd `$0.05` ảnh trước `$0.50–$2.00` video); giữ `< 12` công cụ/`< 32K` trên `1` tác nhân trước khi tách đa tác nhân (`D5.4`, `DC4.2`). |
| **`O`** (`Output & Ontology`) | Đầu ra trả về là gì, định dạng nào (`JSON/MD/DB`), gồm những trường và **Ontology / Key** chuẩn nào? | Nếu ghi thật/không thể hoàn tác $\to$ bật bản sao kiểm chứng + sổ lùi (`D6.5`), thẻ duyệt có chữ ký băm (`D6.4` $\to$ `D7.4`), bảng nguồn trích dẫn (`D3.4`, `D7.3`). |
| **`C`** (`Customer`) | Ai hoặc chặng nào tiếp nhận trực tiếp đầu ra này? | Thiết kế giao diện duyệt nhanh (`D7.1–D7.5`) hoặc chuẩn bàn giao `File-Path-Only` (`D5.4`). |
| **`Im`** (`Impact / Outcome`) | Chặng này tạo ra giá trị thực tế nào và đo thành công bằng chỉ số gì? | Gắn trực tiếp với Ma trận Giá trị & Bộ lọc Không-AI (`DC1`). |
| **`St`** (`Standard Eval`) | Có bộ mẫu đáp án chuẩn (Golden Dataset), tiêu chí chấm hay bài test độc lập nào để kiểm tra AI/code/human? | Bắt buộc tách cổng kiểm chuẩn độc lập (`DC2`) khỏi nhánh tự tiến hóa (`D8`). |
| **`Mo`** (`Monitoring`) | Theo dõi tiến độ, khối lượng, lỗi thế nào? Lưu cố định ở DB/file nào và xem qua Dashboard nào? | Gắn nơi lưu bền vững (`SQLite`/`JSONL`/`Ledger`), bảng theo dõi chi phí/quota (`DC3`, `P3`). |

---

## Bước 2 — Bảng Ánh Xạ Kỳ Vọng Sang Khối `Building Blocks` Chuẩn

Dùng bảng dưới đây để chọn **đúng khối cần thiết** (không lắp thừa) rồi tra tên lá Cấp 3 chính xác trong `SPEC` Mục `3.2–3.4` và khóa ranh giới ở `Mục 3.6` (`G01..G15`):

| Kỳ vọng của Người dùng tại Chặng IPO | Khối Kỹ thuật Cần Ghép (`Build` — 8 Dimensions · 35 MECE Blocks) | Kỷ luật Con người Bắt buộc (`Action` — 5 Disciplines · 22 Hoạt động) | Mở sang Khóa 2 (Chỉ khi Đội `>= 2` / Doanh nghiệp — 5 Pillars · 20 Khối DN) |
| :--- | :--- | :--- | :--- |
| **Chưa biết có cần Agent hay chọn Model/Lệnh gốc nào** (`D1 Models↔Reasoning`) | `D1.1 Model Config` · `D1.2 System Prompt` (mục tiêu, loại trừ, khung tư duy & phản biện) · `D1.3 Reasoning Config` (độ sâu & tham số lượt gọi) | `DC1 Discovery & Validation`: `D1C.1 Non-AI Screening` · `D1C.2 Business Case & Kill Criteria` (`10-20x`) | `—` (Áp dụng ngay từ Pha 0 cho mọi quy mô) |
| **AI hiểu đúng bối cảnh, nhớ lâu, ít lặp lời** (`D2 Context↔Memory`) | `D2.1 Rules Files` · `D2.2 Context Map & Namespaces` · `D2.3 Retrieval Engine` · `D2.4 Memory & Cache Store` | `DC4 Maintenance & Simplification`: `D4C.1 Context Hygiene & Memory Cleanup` | `P2.1 Data Integrity & Freshness SLAs` · `P2.2 Access-Controlled RAG & Knowledge Graph` · `P2.3 Tiered Memory & Near-Miss Bank` |
| **Làm đúng chuẩn nghề, ra khuôn bảng/JSON sạch** (`D3 Skills↔Expertise`) | `D3.1 Skill Manifest` · `D3.2 Skill Playbooks` · `D3.3 Output Schemas` · `D3.4 Evidence Guard` (gắn nguồn & ép từ chối khi thiếu chứng cứ) | `DC5 Knowledge Curation & Training`: `D5C.1 Expert Shadowing & Task Progression` | `P4.1 Golden Templates & Central Registry` |
| **Chạm hệ thống thật, đọc/chạy mã an toàn** (`D4 Tools↔Action`) | `D4.1 Tool Specs & Manuals` (`<100` từ, tách `D3.2` theo `G15`) · `D4.2 Tool Gateway` (1 Lõi Đa Cửa, tách lô, ToolSearch, rút gọn biên) · `D4.3 Async Task Queue` · `D4.4 Execution Sandbox` | `D3C.4 Supply-Chain Vetting & Kill-Switch Drills` + **`G15`** (tách `D4.1` khỏi `D3.2`) | `P4.2 Atomic Packaging & Dual-Lane CI/CD` · `P4.3 GitOps Deployment & Dual BOM` |
| **Tự chạy theo lịch hoặc tự lập kế hoạch linh hoạt** (`D5 Orchestration↔Autonomy`) | `D5.1 Workflow Pipelines` · `D5.2 Daemon & Scheduler` (`Outbox`) · `D5.3 Agent Loop` · `D5.4 Subagent Orchestrator` (`MAX_DEPTH=2`) · `D5.5 Loop & Step Limits` | `D1C.2 Business Case & Kill Criteria` + `D4C.2 Workaround Pruning & Scope Review` | `P3.1 Central AI Gateway & Agent Protocols` · `P3.2 Low-Latency Serving & Overload Protection` · `P3.3 Durable Execution & Model Hosting` · `P3.4 AI FinOps & Quota Management` |
| **Không lộ mật khẩu, không gửi bậy/xóa nhầm** (`D6 Guardrails↔Safety`) | `D6.1 Context Firewall` · `D6.2 Output & Secret Filter` · `D6.3 Agent Identity & RBAC` (SBOM ở `D3C.4`/`P4.3`) · `D6.4 Policy Hooks & Secret Proxy` · `D6.5 Rollback Ledger & Quarantine` (`0-Delete`) · `D6.6 Kill Switch & Cost Caps` | `DC3 Risk Governance & Control` (`D3C.1 Data Classification`..`D3C.5 Risk Tracking & Post-Mortems`) | `P5.1 Network Perimeter & Ephemeral Identity` · `P5.2 Regulatory Compliance & Org Kill Switch` · `P5.3 Operating Model & Workforce Enablement` · `P5.4 Legacy Integration & Staged Rollout` |
| **Người dùng dễ hiểu, bấm duyệt, bẻ lái giữa chừng** (`D7 Interface↔Collaboration`) | Đa kênh Web/Chat/CLI: `D7.1 Command & Trigger UI` · `D7.2 Plan & Steering UI` · `D7.3 Autonomy & Preview UI` · `D7.4 Approval Cards` · `D7.5 Progress & Resume UI` | `D4C.2 Workaround Pruning & Scope Review` (Chỉ nới HITL sang HOTL khi đủ bằng chứng chuẩn) | `P1.1 Operations Dashboard & Shared Kanban` · `P1.2 Centralized Approval Queue` · `P1.3 Shared Case Files & Pinboard` · `P1.4 Omnichannel Enterprise Connectors` |
| **Đo lỗi ngầm & giúp AI tự khôn lên theo thời gian** (`D8 Observability↔Learning`) | `D8.1 Trace & Audit Logs` · `D8.2 Telemetry & Drift Monitor` · `D8.3 Lesson & Skill Miner` · `D8.4 Auto-Tuning Pipeline` (`DSPy/GEPA` chỉ xuất nháp chờ `DC2`) | `DC2 Testing & Evaluation` (`D2C.1 Benchmark & QA Ownership`..`D2C.5 Clean-Room Verification`) + `D5C.2`–`D5C.3` | `P4.4 Telemetry & Continuous EvalOps` (`100/5/1`) + `P2.4 Immutable Audit Logs & Crypto-Erasure` |

---

## Bước 2b — Chẩn đoán Ngược `1 -> N` Từ Triệu Chứng Sang Khối (Chế độ `diagnose`)

> **Mẫu tham chiếu Bọc Ứng dụng Bên Thứ Ba (App-Wrapper Pattern — 4 Tầng `0..3`):** Khi thiết kế trợ lý điều khiển phần mềm ngoài (Email, Zalo, Facebook, Word/Excel...), luôn giữ **1 Lõi bất biến** tại `D4`/`D6` (trên nền hạ tầng/ứng dụng đích), chọn **Cửa giao tiếp** theo môi trường (`CLI` cho máy có terminal, `MCP`/`MCP App` cho chat/OAuth/HITL, thêm `Code Mode` cho lô lớn, và chỉ bật Đặc vụ Phiên dịch khi vượt `>32K` / nguồn ngoài rủi ro), dùng chung `N:1` Sổ tay công cụ (`D4.1`) tách sạch khỏi Tư duy nghề (`D3.2`) theo `G15`, và phân biệt nhánh **Live-State** (`Draft-Only`/`Outbox`) với **Hybrid Artifact-Engine** (`JSON Spec`/`Code Mode` gắn Auto-Verify Gate).

Khi người dùng đến với một con Bot đang chạy lỗi hoặc kém hiệu quả thay vì xây mới từ đầu, KHÔNG bắt đầu bằng cách rải lại quy trình chung:
1. **Khoanh `1–3` Nỗi đau Nguyên tử (`PP-01..PP-27`):** Đối chiếu triệu chứng thật vào `6` nhóm hiệu quả của [`PAIN_TO_BLOCK_1_TO_N_DIAGNOSTIC_MATRIX_V2_2.md`](../../../docs/framework/PAIN_TO_BLOCK_1_TO_N_DIAGNOSTIC_MATRIX_V2_2.md). Tách rạch ròi từng nguyên nhân (ví dụ: *Tụt phong độ khi đổi hãng* `PP-24` khác với *Tự tiến hóa nịnh bợ* `PP-25`; *Xóa nhầm* `PP-16` khác với *Tráo tham số TOCTOU* `PP-17`).
2. **Xuất đủ `3` Tầng Hành động theo Quy mô:** Liệt kê rõ **Khối Kỹ thuật Lõi** lắp ngay, **Khối Mở rộng Doanh nghiệp** (ẩn hoặc hoãn nếu là `Solo`), và **Kỷ luật Con người Đi kèm** để khóa tái phát (luôn giữ `D2C.1` cạnh `D8.3/D8.4` theo luật `G09`, và giữ `D2C.2` cạnh `P4.4` theo `G07`).
3. **Kiểm tra `10` Khoảng trống Thực địa (Mục `4.2` Ma trận V2):** Nếu sự cố thuộc nhóm *ảnh mờ/tiếng ồn trước tìm kiếm*, *1 ca lỗi làm kẹt lô 500 hồ sơ*, *xung đột giữa hai tài liệu đều đã xác thực*, *che PII phía máy trạm* hay *ngắt lời kênh thoại*, phải nói thẳng đây là khoảng trống cần thiết kế lớp tiền xử lý/hạ cấp êm bổ sung chứ không gán ép khối `77` có sẵn.

---

## Bước 3 — Công Thức Xây Đắp Dần 4 Pha (Incremental Build-Up)

Không bao giờ đề xuất bật đủ 18 ngăn ngay tuần đầu. Mọi bản tư vấn đi theo 4 pha tăng dần dựa trên bằng chứng (`P10`):

1. **Pha 0 — Khởi điểm Tối ưu & Kiểm chứng Giá trị:** Thử tối ưu câu lệnh + mô hình tư duy trước; chạy Bộ lọc Không-AI (`DC1.1`) và thử nghiệm thủ công/mô phỏng (`DC1.4`) trên `9–12` ca thật để chứng minh có lãi.
2. **Pha 1 — Lõi Tối giản An toàn (`Mức chạy được ngay`):** Lắp `D2.1–D2.2` (ngữ cảnh nền), `D3.1–D3.2` (cửa kỹ năng sạch), `D4.1` (`<12` công cụ) cùng **`3` Rào bất biến** (tách dữ liệu nhạy cảm & ghi qua bản sao `D6.1/D6.5`, con người duyệt lệnh phá hủy `D6.4/D7.4`, cầu chì ngân sách `D5.5/D6.6`).
3. **Pha 2 — Điều phối, Giao diện Kiểm soát & Cổng Eval Độc lập:** Khi lõi đã ổn, mới thêm tự động hóa/tự chủ (`D5.1–D5.3`), bề mặt duyệt/bẻ lái (`D7.2–D7.3`) và khóa bộ test mù `60/40` do người độc lập giữ (`DC2`).
4. **Pha 3 — Tự Tiến hóa, Mở rộng Doanh nghiệp & Tháo cùm Quý:** Kích hoạt `D8` (đề xuất kỹ năng mới từ `>=3` ca lỗi qua cổng `DC2`), mở các trụ cột `P1..P5` đúng theo Hồ sơ Quy mô, và chạy kiểm định tháo cùm mỗi quý (`DC4.2–DC4.3`) tỉa bỏ luật ép mô hình cũ mà vẫn giữ `3` rào bất biến.
