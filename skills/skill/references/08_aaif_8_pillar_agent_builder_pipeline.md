# Quy Trình 8 Trạm Chế Tác Nhân Sự Ảo (`skill`) & Chuẩn Quốc Tế AAIF (`agentskills.io`) (`v5.0`)

> **Mã hiệu chuẩn:** `REF-GSWA-08-AAIF-8PILLAR-V5`
> **Phiên bản:** `5.0.0` (Đồng bộ Khung 7 Cấp nâng cấp phi tuyến tính & 3 Nhóm Hành động Vận hành)
> **Chủ quản:** Tổ 5 ``skill` builder` (kiêm `@SkillPackagerAndHandover`) dưới trướng `system architect`
> **Nguồn gốc kiến trúc:** Hợp nhất kết quả nghiên cứu 8 Trụ cột Nhân sự Ảo (`SUB01..SUB08`), chuẩn [`AAIF-BOK`](../../../docs/framework/README.md) ([`SPEC gốc`](../../../docs/framework/SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md)), phương pháp `S-I-P-O-C-Im-St-Mo` ([`SPEC_SIPOC_IMSTMO_METHODOLOGY.md`](../../../docs/framework/SPEC_SIPOC_IMSTMO_METHODOLOGY.md)), Khung 7 Cấp Nâng Cấp Lắp Ghép (`0..6` tương thích ngược) & 3 Nhóm Hành Động Vận Hành ([`01_seven_tier_architecture_and_taxonomy.md`](01_seven_tier_architecture_and_taxonomy.md)), Ngữ pháp Đa Lệnh 3 Ghế và Tiêu chuẩn Mở Quốc tế AAIF (`agentskills.io`) tương thích `skillos_plugin.json` (`docs/framework/skill_os/`).

---

## 1. Bối Cảnh Thực Nghiệm & Định Vị Vai Trò (`WHAT` & `WHY`)

Để chấm dứt tình trạng chồng chéo giữa các đầu mối, Command Center quy hoạch **một đầu mối thực thi duy nhất** khi cần thiết kế, đóng gói, nâng cấp hoặc kiểm toán một Nhân sự Ảo (`AI Agent`), Quy trình tự động (`Workflow`) hay Kỹ năng (`Skill`):

1. **`architect` (`architect` — Tổng Công Trình Sư):** Giữ vai trò Nhạc trưởng chiến lược, duyệt đề bài R&D lớn và điều phối `5` Tổ chuyên trách `research-track` $\to$ `skill`.
2. **`/skill` (Tổ 5 `skill` — `skill`):** Là đầu mối chế tác, đóng gói, phản tư và kiểm toán trực tiếp.
3. **`subskills/` nội bộ của Tổ 5:**
   - `skill-creator/` là thư viện nguồn ngoài (`upstream_vendor_library`), chỉ dùng để đo cắt câu chữ thừa (`lint_cruft.py`) và đóng gói nén (`package_skill.py`), miễn đồng bộ chuẩn sửa đổi nội bộ.
   - `skill-agent-auditor/` chịu trách nhiệm kiểm định 8 cổng qua Tầng 1 cơ học và Tầng 2 quạt song song `4+2` đặc vụ độc lập.
   - `skill-reflection/` chịu trách nhiệm tự phản tư 7 lớp trên cả 7 cấp nâng cấp phi tuyến tính (`1..7B`).
   - `sipoc-agent-architect/` chịu trách nhiệm bóc tách quy trình AI Agent thành từng chặng `S-I-P-O-C-Im-St-Mo` (`Full` hoặc `Compact`), khóa phân vai `Code / LLM / Human` (`Can Skip Human?`), `Ontology` đầu ra, chuẩn `St` và nơi lưu `Mo`.
4. **`registry-owner` (`registry reviewer`):** Giữ quyền duyệt biên chế chính thức và đăng bạ vào bảng danh bạ nhân sự `INDEX.md`.

---

## 2. Quy Trình 8 Trạm Chế Tác (`HOW`)

- **Trạm 1 — Cổng Chẩn Đoán Phi Tuyến Tính (`S-I-P-O-C-Im-St-Mo` + Mục Tiêu Đầu Ra):** Áp dụng [`01_seven_tier_architecture_and_taxonomy.md`](01_seven_tier_architecture_and_taxonomy.md) kiểm đối chứng Khởi điểm bằng tối ưu câu lệnh gốc/từ khóa tư duy trước để chặn đóng gói việc `1` lần (Mã `0`); phân tách **7 Cấp nâng cấp Build** khỏi **3 Nhóm Hành động Vận hành**: ngữ cảnh `Index.md` (Khía cạnh `1`), kỹ năng thuần lời nói (`--type skill`, Khía cạnh `2`, miễn `scripts/`), lắp thẳng công cụ (Khía cạnh `3` — chọn theo 7 công năng, Data Locality & Danh mục 13 đồ nghề), dây chuyền cố định (Khía cạnh `4`, `--type workflow`, không dựng Văn phòng Sống), hoặc Agent tự chủ linh hoạt bật thẳng không cần qua Khía cạnh 5 (`--type agent`, Khía cạnh `5–6`, đủ Văn phòng Sống `5` tệp).
- **Trạm 2 — Kiến Trúc 8 Trụ Cột & Hợp Đồng Hai Chiều (`SUB01..SUB08`):** Với Cấp 6–7, thiết kế đồng bộ `SKILL.md` (`<= 150` dòng cho Agent, `<= 300` dòng cho kỹ năng thư viện — khóa cứng lỗi dưới `--strict-v5` khi khai báo `cc.aspects`, `100%` đường dẫn tương đối) gắn với `JD.md` (`<= 150` dòng) chứa đủ tầm nhìn/`OKR`/`KPI`, cá tính, phạm vi tự quyết `can_decide`/`must_escalate`, đường dẫn môi trường và nhịp thức dậy; giữ đồng bộ phiên bản `JD.md` ↔ mọi `skills_owned` (cả dạng danh sách nhiều dòng lẫn mảng YAML nội tuyến `[...]`).
- **Trạm 3 — Chuẩn Hóa Mở AAIF (`agentskills.io`):** Đủ trường `name` (`kebab-case`), `description` hợp lệ `PyYAML` (bọc ngoặc kép khi chứa `: `) đạt chuẩn S.T.N. (`<= 180` ký tự, Hub `<= 200`, đủ cả vế dương Làm gì + Dùng khi nào và vế âm Không dùng khi nào), `license`, `compatibility`, `metadata` có tiền tố (`cc.version`, `cc.aspects` dạng chuỗi CSV có ngoặc kép, tùy chọn `cc.type`), mục `## Gotchas` thực tế, và CLI `scripts/*.py` không tương tác (`0` lời gọi `input()`). **Loại bỏ trường `when_to_use`**, **cấm nhồi mã nội bộ** (`A-xx`, `education-domain-xx`) hoặc tự quy chiếu `/<ten-skill>` hay rò hạ tầng vào `description`, chốt chế độ kích hoạt (tự động / chờ duyệt / quy tắc thư mục) và đối xứng loại trừ hai chiều với kỹ năng láng giềng.
- **Trạm 4 — Đóng Gói 4 Lớp, Dữ Liệu Tĩnh `assets/` & An Toàn 3 Lớp:** Tách lớp rõ `SKILL.md`, `references/` (tách khi hướng dẫn `> 30` dòng / `>= 3` nhánh), `assets/` (bảng tra cứu tĩnh), `templates/`, `scripts/` (và `workflows/` nếu có luồng `run_workflow` `[Antigravity Native]`). Mọi công cụ chọn đúng trong **Danh mục 13 đồ nghề** và phân biệt **`Plugin`** (gói cài đặt trọn bộ `plugin.json` gồm kỹ năng, quy tắc, đầu nối, chốt gác) với **`Connector`** (cầu nối xác thực tài khoản đọc/ghi dữ liệu sống qua `MCP`), khóa đồng bộ **Hàng rào 3 lớp** (`Settings`/`Hooks` Xanh–Vàng–Đỏ $\to$ thư mục đệm $\to$ bất biến CLI kiểm chứng thật, `--dry-run`/duyệt nháp, hoàn lại/`0-Delete`, `cli_telemetry.jsonl`) kèm kỷ luật chống lỗi im lặng.
- **Kho khuôn mẫu, ví dụ & kiểm thử (`templates/`, `examples/`, `evals/`):** [`SKILL_TEMPLATE_ENTERPRISE.md`](../templates/SKILL_TEMPLATE_ENTERPRISE.md) · [`SKILL_TEMPLATE_MINIMAL.md`](../templates/SKILL_TEMPLATE_MINIMAL.md) · [`CONNECTORS_TEMPLATE.md`](../templates/CONNECTORS_TEMPLATE.md) · [`INPUT_OUTPUT_CONTRACT_SCHEMA.json`](../templates/INPUT_OUTPUT_CONTRACT_SCHEMA.json) · [`WORKFLOW_SOP_MARKDOWN_TEMPLATE.md`](../templates/WORKFLOW_SOP_MARKDOWN_TEMPLATE.md) · [`WORKFLOW_DAG_PYTHON_TEMPLATE.py`](../templates/WORKFLOW_DAG_PYTHON_TEMPLATE.py) · [`DYNAMIC_WORKFLOW_TEMPLATE.py`](../templates/DYNAMIC_WORKFLOW_TEMPLATE.py) · [`example_skill_cinematic_prompt.md`](../examples/example_skill_cinematic_prompt.md) · [`example_workflow_credit_risk.md`](../examples/example_workflow_credit_risk.md) · [`evals/README.md`](../evals/README.md).
- **Trạm 5 — Kiểm Tra Chọn Đúng Kỹ Năng (`60/40`, Chống Gọi Quá Mức & Đối Chứng Gốc):** Kiểm tra lệch danh mục trước khi đo bằng `eval_trigger.py --check-drift` (`eval_drift_gate`); với kỹ năng trọng yếu, kiểm thử bộ truy vấn thực tế chia `60/40` chống học vẹt pha câu bẫy láng giềng sát biên và câu thăm dò chống gọi quá mức, kết hợp đối chứng A/B chứng minh vượt Chatbot thuần túy trước khi chốt `description`.
- **Trạm 6 — Thẩm Định Độc Lập `4+2` Đặc Vụ (`[Antigravity Native]`):** Với AI Agent Cấp 6–7, kỹ năng Cấp 4–5 có tín hiệu tác động hệ thống/ghi sửa hoặc khi bật `--deep`, dùng [`audit_fanout_workflow.py`](../subskills/skill-agent-auditor/workflows/audit_fanout_workflow.py) qua `run_workflow` `[Antigravity Native]` tách `4` khía cạnh kiểm toán + `2` nhánh phản tư trong phòng sạch cô lập ngữ cảnh (gọn còn `2` nhánh cho Cấp 3 tĩnh hoặc Cấp 4–5 chỉ-đọc không `--deep`/`--office`), rồi hậu kiểm trích dẫn nguyên văn và trạng thái Tầng 1 bằng `--verify-verdicts --tier1-report` (tự động suy diễn `--min-aspects` = `6` cho Agent/`--with-reflection`, `2` cho Cấp 3 tĩnh, `4` cho gói thường; đặt lại cầu chì sau `3` lượt lỗi cần `--approval-ref` chuẩn `PROP-YYMMDD-NN` / `CEO-*` / `RM-*`). (Ngoài Antigravity xuất JSON prompt bằng `--emit-blind-prompts` cho bộ điều phối ngoài.)
- **Trạm 7 — Kiểm Toán Cơ Học Đạt `0 Error`:** Chạy `lint_skill_package.py --strict-v5`, `audit_skill_or_agent.py --strict-v5 --require-tests`, và `pytest -p no:asyncio` đạt `100% PASS`.
- **Trạm 8 — Nghi Thức Bàn Giao 3 Đầu Mối:** Trình `registry-owner` duyệt biên chế `INDEX.md`, đấu nối Bước 11 vào Agent thụ hưởng, và khóa sổ với `project-tracker` + `assistant`.

---

## 3. Tám Hệ Cơ Quan Của Nhân Sự Ảo (`SUB01..SUB08`) & Ngữ Pháp 3 Ghế

Mọi AI Agent Cấp 6–7 xuất xưởng từ `/skill` phải bảo đảm đủ `8` trụ cột:
1. **`SUB01` — Căn Cước & Nạp Tiệm Tiến:** Khớp phiên bản 4 mắt xích và bảo vệ khối `<identity>`.
2. **`SUB02` — Bàn Làm Việc & Vùng Nháp:** Tách kho tri thức chỉ-đọc với vùng nháp Sprint/`scratch/`.
3. **`SUB03` — Phạm Vi Tự Quyết & Cổng An Toàn:** Khai báo `can_decide` vs `must_escalate`, giữ tối đa `10` công cụ mỗi bước.
4. **`SUB04` — Giao Tiếp Đa Agent & Hợp Đồng:** Chuyển giao chỉ truyền đường dẫn tệp kèm khuôn JSON cứng và độ sâu gọi tối đa `3`.
5. **`SUB05` — Tự Kiểm Tra & Chữa Lành:** Kịch bản khi gặp lỗi kèm giới hạn số lần thử tối đa và cơ chế tự phục hồi cho tác vụ chạy định kỳ tại [`09_specialized_skill_pack_gates.md`](09_specialized_skill_pack_gates.md).
6. **`SUB06` — Bộ Nhớ Bền Vững & Rút Kinh Nghiệm:** Đúc kết vào `Memory.md <= 150` dòng; sửa quy trình chung qua đề xuất Dòng 2 chờ duyệt.
7. **`SUB07` — Nhịp Thức Dậy Chủ Động:** Khai báo rõ gọi theo lệnh, theo sự kiện hay theo lịch định kỳ có kiểm soát ngân sách.
8. **`SUB08` — Đo Lường Hiệu Suất:** Ghi `cli_telemetry.jsonl` và kiểm thử trên thư mục cô lập `tmp_path`.

**Ngữ pháp Đa Lệnh 3 Ghế & Vị trí lưu:** Phân rõ Ghế 1 (Chủ trì), Ghế 2 (Lăng kính/Khuôn mẫu), Ghế 3 (Công cụ/Hàm con). Kỹ năng dùng chung đặt tại `skills/` (SSOT duy nhất); kỹ năng phụ phục vụ `1-1` cho Agent mẹ đặt trong `subskills/` (sâu tối đa `1` cấp); gói vendor đặt trong kho lạnh ngoài workspace.

---

## 4. Điểm Mù & Giả Định Rủi Ro Cần Kiểm Soát

- **Tránh đóng gói cồng kềnh cho việc nhỏ:** Tác vụ hỏi đáp Cấp 2–3 hoặc dây chuyền cố định Cấp 5 không được ép dựng Văn phòng Sống `5` tệp; chỉ bật quạt song song `4+2` cho Agent Cấp 6–7, kỹ năng Cấp 4–5 có tác động hệ thống/ghi sửa hoặc khi chạy kiểm tra sâu `--deep` (gói Cấp 3 tĩnh và Cấp 4–5 chỉ-đọc thu gọn còn `2` nhánh).
- **Giới hạn của kiểm tra tĩnh:** `lint_skill_package.py` kiểm chứng cấu trúc và AST không tốn token, không thay thế được kiểm thử chọn đúng kỹ năng (`60/40`) ngoài thực tế.
