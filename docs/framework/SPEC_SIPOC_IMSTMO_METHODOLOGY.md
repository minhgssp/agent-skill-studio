# SPEC Nâng cấp /skill và /ai4all theo Cấu trúc S-I-P-O-C-Im-St-Mo

> **Phạm vi:** Tài liệu đặc tả chuẩn tại `docs/framework/` - Chuẩn hóa phương pháp thiết kế và tự đánh giá AI Agent theo 8 trục `S-I-P-O-C-Im-St-Mo`, đồng thời vận hành sub-skill dùng chung [`sipoc-agent-architect`](../../skills/skill/subskills/sipoc-agent-architect/SKILL.md) theo nguyên tắc Zero-Clone SSOT. Liên kết trực tiếp [`SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md`](SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md) & [`PAIN_TO_BLOCK_1_TO_N_DIAGNOSTIC_MATRIX_V2_2.md`](PAIN_TO_BLOCK_1_TO_N_DIAGNOSTIC_MATRIX_V2_2.md).

## 1. WHAT

- **Mục tiêu 1 - Bảng tự đánh giá 8 trục:** Bổ sung đánh giá hiện trạng và nâng cấp toàn bộ quy trình cốt lõi của `/skill` (4 bước) và `/ai4all` (3 bước chính) theo chuẩn `S - I - P - O - C - Im - St - Mo`.
- **Mục tiêu 2 - Chế tác sub-skill `sipoc-agent-architect`:** Đặt duy nhất một bản SSOT tại `skills/skill/subskills/sipoc-agent-architect/` (`depth <= 1`, `version: "5.2.0"`) để mọi Skill và Subagent thiết kế hệ AI Agent thành từng chặng nhỏ độc lập.
- **Mục tiêu 3 - Phân tầng 3 nấc trình bày và chống hình thức:** Áp dụng lộ trình 3 nấc gồm `Pha 0 IPO 3 trục` cho bước thăm dò nhanh, chế độ `Compact` cho skill đơn lẻ chạy thật (tách bắt buộc `S-I`, `P` kèm `Can Skip Human?`, `O` kèm `Ontology Key`; gộp gọn `C / Im / St / Mo`), và chế độ `Full` 8 trục cho hệ nhiều chặng hoặc rủi ro cao (bắt buộc kèm luồng lỗi `Fallback / Escalation` ở `P` và `O`). Áp dụng đồng thời luật chống hình thức cho `Im / St / Mo` và phép thử 3 mốc thời điểm để tách dứt điểm `O - St - Im`.
- **Hợp đồng 8 trục `S-I-P-O-C-Im-St-Mo`:** Mọi bản thiết kế hoặc tự kiểm định quy trình đều phải điền đủ 8 thành phần sau.

| Trục | Ý nghĩa cốt lõi | Trường bắt buộc phải tường minh |
| :--- | :--- | :--- |
| **`S - I`** | Supplier và Input | Nguồn cung cấp dữ liệu (User, Local File/DB, External Web/API), mức độ tin cậy đầu vào và định dạng/trường dữ liệu thô |
| **`P`** | Process | Cơ chế xử lý và mô hình tư duy áp dụng; tách rõ phần **Script/Code**, phần **LLM** và phần **Human**; trả lời rõ **Có thể skip role của Human ở bước này không** (`No` / `Conditional-HOTL` / `Yes`) |
| **`O`** | Output | Sản phẩm trả về của Agent/LLM/Code, định dạng chuẩn (Markdown/JSON/YAML/SQLite), danh sách trường dữ liệu và **Ontology / Key schema** cố định |
| **`C`** | Customer | Đơn vị tiếp nhận trực tiếp đầu ra (CEO, User, Subagent kế tiếp, Script cổng kiểm tra, hoặc Dashboard) |
| **`Im`** | Impact / Outcome | Tác động thực tế, kỳ vọng người dùng, tiêu chí thành công và chỉ số đo giá trị sau bước đó |
| **`St`** | Standard Dataset / Evaluation | Bộ mẫu đáp án tham khảo (Golden Cases), rubric chấm điểm và bài kiểm thử độc lập cho AI/Human/Code |
| **`Mo`** | Monitoring | Cơ chế theo dõi tiến độ, khối lượng và chất lượng đầu ra; nơi lưu trữ cố định (DB/JSONL/Ledger) và bảng theo dõi/Dashboard |

## 2. WHY

### 2.1. Khoảng trống trước nâng cấp của /skill và /ai4all

- **Thiếu vắng trục `S-I` phân tầng tin cậy:** Quy trình cũ chỉ gọi chung là đọc bối cảnh hoặc nhận yêu cầu, chưa tách nguồn đầu vào nội bộ vs dữ liệu ngoài không đáng tin cậy.
- **Thiếu minh bạch phân vai `Code / LLM / Human` ở trục `P`:** Chưa bắt buộc trả lời câu hỏi `Có thể skip role của Human ở bước này không`, dẫn tới tình trạng hoặc hỏi người dùng quá nhiều ở bước thuần cơ học, hoặc bỏ qua chốt duyệt ở bước rủi ro cao.
- **Chưa khóa `Ontology / Key schema` ở trục `O`:** Nhiều bước chỉ mô tả định tính sản phẩm đầu ra thay vì định danh các trường khóa bắt buộc để truyền cho mắt xích sau.
- **Đứt gãy giữa `St` và `Mo`:** Cổng kiểm định `lint` và `pytest` có tồn tại ở lớp code nhưng thiếu bộ mẫu tham khảo chuẩn cho khâu chẩn đoán kiến trúc (`Trạm 1`), và kết quả theo dõi (`Mo`) chưa gắn chặt một đầu mối lưu trữ cố định ở từng chặng.

### 2.2. Tự đánh giá hiện trạng /skill theo 8 trục

| Bước của `/skill` | `S - I` | `P` (Code / LLM / Human & Skip Human?) | `O` & Ontology Key | `C` | `Im` | `St` (Standard Eval) | `Mo` (Monitoring & Storage) | Lỗ hổng cần nâng cấp |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bước 1: Chẩn đoán phi tuyến & IPO tại Trạm 1** | **S:** User, `01_seven_tier...md`, `INDEX.md`. **I:** Yêu cầu tạo/nâng cấp skill, ngữ cảnh kho | **Code:** Chưa có script bắt buộc. **LLM:** Lọc 8 Khía cạnh, No-AI Filter, IPO. **Human:** Chốt phạm vi. **Skip Human:** `No` với skill mới/rủi ro cao; `Conditional-HOTL` với hotfix nhỏ | **O:** Bản phác thảo khối & định tuyến `CREATE/UPGRADE`. **Key hiện có:** chưa chuẩn hóa YAML/bảng key | Trạm 2 chế tác và người duyệt biên chế duyệt biên chế | Chặn tạo trùng skill, đúng ranh giới 1-N và 8-5-5 | **Thiếu:** Chưa có bộ Golden Cases cho Trạm 1 IPO | **Thiếu:** Chỉ ghi tự do trong chat hoặc draft, chưa nối ledger cố định | Phải tích hợp khung `S-I-P-O-C-Im-St-Mo` vào `Trạm 1` của `08_aaif...md` và gắn ontology key |
| **Bước 2: Đóng gói & Cài rào chắn kỹ thuật** | **S:** Kho template `skills/skill/`, User spec. **I:** Phác thảo Trạm 1, đặc tả Sprint | **Code:** `init_skill.py`, script nghiệp vụ. **LLM:** Viết `SKILL.md`, `references/`, `templates/`. **Human:** Duyệt spec trước code. **Skip Human:** `Conditional-HOTL` (cần người duyệt spec với tác vụ lớn) | **O:** Thư mục skill chuẩn v5.2.0 (`SKILL.md`, `references/`, `scripts/`, `evals/`). **Key:** `name`, `description`, `cc.*`, `version` | Người dùng cuối và Bước 3 Phản tư | Tạo đúng cấu trúc 3 tầng Progressive Disclosure, không lỗi Unicode/đường dẫn | `init_skill.py` schema check + `evals/*.json` trigger evals | Lưu phiên bản trong `SKILL.md`, `JD.md`, `sprint_log.db` | Bổ sung định tuyến gọi `sipoc-agent-architect` khi tạo/nâng cấp AI Agent workflow |
| **Bước 3: Phản tư 7 lớp qua `skill-reflection`** | **S:** Bản thảo `SKILL.md`, `08_aaif...md`, khung 8-5-5. **I:** Thư mục skill vừa soạn | **Code:** Chưa tách bước quét định lượng tự động. **LLM:** Quét 7 lăng kính, 7 lỗi tư duy, 3 nhóm hành động. **Human:** Duyệt 4 giỏ hành động. **Skip Human:** `No` ở bước duyệt 4 giỏ hành động khi có thay đổi SOP | **O:** Biên bản 4 giỏ hành động. **Key:** `aspect_gap`, `action_bucket`, `p0_fix` | Bước 2 chỉnh sửa lại hoặc Bước 4 Kiểm toán | Phát hiện điểm mù non-linear, chống nhồi prompt vào chữ thay vì code | Rubric 7 lăng kính và 7 lỗi tư duy trong `skill-reflection/SKILL.md` | Ghi nhận vào Sprint `handoff.md` / `LESSON_EFFECTIVENESS_LEDGER.md` | Thêm cổng kiểm tra `Can Skip Human?`, `Output Ontology`, `St` và `Mo` trong `skill-reflection` |
| **Bước 4: Kiểm toán 8 cổng qua `skill-agent-auditor`** | **S:** Mã nguồn skill trên đĩa, bộ test CLI. **I:** Đường dẫn gói skill cần kiểm định | **Code:** `lint_skill_package.py --strict-v5`, `pytest -p no:asyncio`, `run_audit.py`. **LLM:** Quạt `4+2` subagent chấm mù. **Human:** Phán quyết VETO nếu thất bại. **Skip Human:** `Yes` ở Tầng 1 cơ học; `No` khi xử lý VETO Dòng 2 | **O:** Báo cáo PASS/VETO (`0 errors, 0 warnings`). **Key:** `errors`, `warnings`, `gate_status`, `verdict` | CEO / Chủ sở hữu repo / Trạm bàn giao `HANDOVER` | Bảo đảm chất lượng xuất xưởng khách quan, chống ảo giác tự khen | Bộ test `tests/test_skill_audit_and_cli_gates.py` và Golden holdout evals | Lưu kết quả trong `evals/` và nhật ký Sprint `audit` | Khóa parity giữa `SKILL.md`, `subskills/`, `JD.md` và cập nhật bộ kiểm định cho subskill mới |

### 2.3. Tự đánh giá hiện trạng /ai4all theo 8 trục

| Chặng của `/ai4all` | `S - I` | `P` (Code / LLM / Human & Skip Human?) | `O` & Ontology Key | `C` | `Im` | `St` (Standard Eval) | `Mo` (Monitoring & Storage) | Lỗ hổng cần nâng cấp |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Chặng 1: Sàng lọc Quy mô & Khai thác Vấn đề (Bước 0-1)** | **S:** User / Chủ doanh nghiệp. **I:** Mô tả quy trình hiện tại, điểm nghẽn, kỳ vọng tần suất và rủi ro | **Code:** Không dùng ở bước phỏng vấn mở. **LLM:** Hỏi tối đa 3-4 câu khóa bối cảnh, áp dụng No-AI Filter. **Human:** Trả lời xác nhận bài toán thật. **Skip Human:** `No` (người dùng phải xác thực nỗi đau và mức chịu rủi ro) | **O:** Hồ sơ bài toán & Quy mô (`Cá nhân` vs `Doanh nghiệp` hoặc `Không cần AI`). **Key:** `scale_tier`, `no_ai_pass`, `primary_pain` | Chặng 2 Bóc tách chặng | Tránh lắp AI vào bài toán chỉ cần script 10 dòng hoặc chưa rõ mục tiêu | Trigger evals tại `ai4all_trigger_eval_cases.json` | Chưa có file log lưu trữ cố định ngoài hội thoại | Cần nối sang `S-I-P-O-C-Im-St-Mo` ngay ở output hồ sơ để không rơi dữ kiện |
| **Chặng 2: Bóc tách `S-I-P-O-C-Im-St-Mo` & Chẩn đoán 1->N (Bước 2-2b)** | **S:** Hồ sơ Chặng 1, `PAIN_TO_BLOCK_1_TO_N_DIAGNOSTIC_MATRIX.md`, `00_nen_tang_ipo`. **I:** Quy trình nghiệp vụ thô và danh sách nỗi đau | **Code:** Tra cứu ID nỗi đau/khối chuẩn (`PP-*`, `D*.*`). **LLM:** Chia chặng nhỏ độc lập, phân vai Code/LLM/Human, ánh xạ 1-N sang 77 khối. **Human:** Xác nhận quyền quyết định ở từng chặng. **Skip Human:** `Conditional-HOTL` (bắt buộc duyệt nếu chặng có hành động ghi/xóa/chi tiền) | **O:** Bảng chặng `S-I-P-O-C-Im-St-Mo` (Full hoặc Compact) + danh sách mã khối đề xuất. **Key:** `step_id`, `can_skip_human`, `ontology_keys`, `block_ids`, `pp_ids` | Chặng 3 Lập lộ trình và `/skill` triển khai | Chỉ rõ từng khối vật lý cần lắp đúng chỗ, loại bỏ thiết kế chung chung | Thiếu bộ Golden Case mẫu 3 chặng chuẩn để đối chiếu bản tư vấn | `Consultation Blueprint` markdown (chưa có dashboard riêng cho phiên tư vấn) | Nâng cấp `SKILL.md`, `ipo_consultation_playbook.md`, `consultation_blueprint.md` sang chuẩn 8 trục |
| **Chặng 3: Xếp Lộ trình 4 Pha & Giao việc Thực thi (Bước 3-5)** | **S:** Bảng Chặng 2, kho khối `8-5-5`, tài liệu Khóa 1 & Khóa 2. **I:** Danh sách khối thiếu, mức ưu tiên nỗi đau | **Code:** Chưa có script kiểm đếm độ phủ block. **LLM:** Xếp 4 Pha (Pha 0-3), chỉ rõ vị trí cấu hình (`AGENTS.md`, `SKILL.md`, `hooks`, `DB`), gán tiêu chí đo `Im/St/Mo`. **Human:** Phê duyệt lộ trình đầu tư. **Skip Human:** `No` (người dùng phải chọn pha triển khai và ngân sách) | **O:** `Consultation Blueprint` hoàn chỉnh có 5 phần. **Key:** `phase_0_3`, `target_artifact_path`, `verification_gate`, `monitoring_sink` | Người vận hành tự làm hoặc gọi `/skill` để chế tác code | Người nhận biết chính xác phải sửa file nào, đo bằng gì và theo dõi ở đâu | Chưa có rubric tự chấm Blueprint (thiếu check 8 trục đủ cột) | Ghi vào báo cáo Blueprint cho người dùng; chưa có bảng tổng hợp | Gắn rubric 8 trục và gọi `sipoc-agent-architect` trong `SKILL.md` và `templates/` |

## 3. HOW

### 3.1. Kiến trúc Sub-skill Dùng chung `sipoc-agent-architect`

- **Vị trí SSOT duy nhất:** Tạo tại `skills/skill/subskills/sipoc-agent-architect/` (`depth = 1`, cùng cấp với `skill-creator`, `skill-agent-auditor`, `skill-reflection`) và KHÔNG sao chép sang `skills/ai4all/`.
- **Cơ chế dùng chung:** `/skill` tham chiếu trực tiếp qua `subskills/sipoc-agent-architect/SKILL.md`; `/ai4all` tham chiếu tương đối qua `../skill/subskills/sipoc-agent-architect/SKILL.md`.
- **Cấu trúc tệp của `sipoc-agent-architect`:**

| Tệp | Vai trò | Ràng buộc kỹ thuật |
| :--- | :--- | :--- |
| `SKILL.md` | Cổng điều phối chọn `Full` hay `Compact`, bảng định nghĩa 8 trục, luật bất biến và Gotchas | `version: "5.2.0"`, `<= 90` dòng, `description <= 180` ký tự có đủ `Dùng khi...` và `Không dùng...`, dẫn link 100% các tệp con |
| `references/01_sipoc_imstmo_methodology.md` | Sổ tay phương pháp 8 trục: phân loại nguồn `S`, phép thử `Can Skip Human?`, thiết kế Ontology `O`, quy tắc gập `Compact`, ánh xạ `4x20 \| 8-5-5` | Đọc trước khi chẩn đoán quy trình phức tạp |
| `templates/SIPOC_IMSTMO_STEP_TEMPLATE.md` | Mẫu chép dùng ngay cho cả chế độ `Full` (8 phần tách biệt) và `Compact` (gộp `C / St / Mo` nhưng giữ nguyên tách biệt `S-I`, `P`, `O` và `Can Skip Human?`) | Không chứa chuỗi hướng dẫn thừa hoặc ký tự hỏng UTF-8 |
| `examples/example_sipoc_imstmo_skill_and_ai4all.md` | Hai ví dụ đối chứng đầy đủ: (1) AI Kế toán 3 chặng chế độ `Full`; (2) Một skill kiểm định đơn lẻ chế độ `Compact` | Có đủ Ontology key, Golden eval `St` và nơi lưu `Mo` thực tế |

### 3.2. Ánh xạ `S-I-P-O-C-Im-St-Mo` sang Khung `4x20 | 8-5-5`

| Trục `S-I-P-O-C-Im-St-Mo` | Chiều Kỹ thuật `D1..D8`, Kỷ luật `DC1..DC5` và `7` Cấp `1..7B` | Trụ cột Khóa 2 `P1..P5` khi mở rộng Enterprise |
| :--- | :--- | :--- |
| **`S - I`** | `D2` Ngữ cảnh, Tri thức & Trí nhớ (`D2.1..D2.3`), `D4` Công cụ & Hộp cát (`D4.1..D4.2` nạp dữ liệu & cấp quyền đọc tối thiểu), `D6.1` Tường lửa Ngữ cảnh (`Trusted` vs `Untrusted`) | `P2` Dữ liệu, Tri thức & Kiểm toán (`P2.1..P2.2` sẵn sàng dữ liệu & RAG `ACL/ABAC`) |
| **`P` (`Code / LLM / Human`)** | `D1` Chọn Model & Tối ưu Lệnh gốc (`D1.1..D1.3`), `D3.2` Cẩm nang Nghề, `D5` Vòng chạy & Điều phối (`D5.1` Code tất định vs `D5.3` LLM tự chủ vs `D5.4` Đa tác nhân theo `7` Cấp `ASP-1..7B`), `D7.4` Thẻ Duyệt Human (`Can Skip Human?`) | `P1` Trải nghiệm Con người & Trạm Duyệt (`P1.2` hàng đợi duyệt) & `P3` Hạ tầng, Định tuyến & FinOps (`P3.1..P3.3` định tuyến & thực thi bền vững) |
| **`O` (Format & Ontology Key)** | `D3.3..D3.4` Hợp đồng Cấu trúc, Trích dẫn & Chuẩn Phương thức, `D5.4` Bàn giao 3C có kiểu giữa các tác nhân ở Cấp `ASP-7A/7B` | `P2` Dữ liệu, Tri thức & Kiểm toán (`P2.3..P2.4`) & `P4` Đường nhựa Nền tảng & Ngày 2 (`P4.1..P4.3` chuẩn hóa tạo phẩm & BOM) |
| **`C`** | `D7` Giao diện Người AI & Kiểm soát Chung (`D7.1..D7.5` người dùng cuối) hoặc tác nhân nhận bàn giao ở Cấp `ASP-7A/7B` (`D5.4`) | `P1` Trải nghiệm Con người & Trạm Duyệt (`P1.1..P1.4`) & `P5` Tổ chức, Định danh & Pháp lý (`P5.1..P5.3` cổng vận hành nội bộ) |
| **`Im`** | `DC1` Đóng khung Bài toán & Giá trị (`D1C.1..D1C.3` bộ lọc Không-AI, kinh tế đơn vị, `MVQ/ARD`) | `P3` Hạ tầng, Định tuyến & FinOps (`P3.4` trần ngân sách & ROI) & `P5` Tổ chức, Định danh & Pháp lý (`P5.4` DORA & chuyển đổi) |
| **`St`** | `DC2` Kiểm thử & Nghiệm thu Độc lập (`D2C.1..D2C.5` Golden Cases `60/40`, Rubric 8 bước) + `D8.3..D8.4` Đề xuất cải tiến chờ `DC2` duyệt | `P4` Đường nhựa Nền tảng & Ngày 2 (`P4.2`, `P4.4` CI/CD 2 làn & EvalOps tổ chức) |
| **`Mo`** | `D8.1..D8.2` Cảm biến Dấu vết & Drift Telemetry + `DC3` Quản trị Rủi ro & Giám sát (`D3C.5`) + `DC4` Bảo trì & Tháo cùm (`D4C.1..D4C.4`) + `DC5` Dạy Máy Liên tục (`D5C.1..D5C.3`) | `P2` Dữ liệu, Tri thức & Kiểm toán (`P2.4` WORM 7 năm), `P3` Hạ tầng, Định tuyến & FinOps (`P3.4` quota), `P4` Đường nhựa Nền tảng & Ngày 2 (`P4.4` OTel GenAI) & `P5` Tổ chức, Định danh & Pháp lý (`P5.2`) |

### 3.3. Danh sách tệp nâng cấp trên `/skill` và `/ai4all`

1. **`skills/skill/SKILL.md`:** Khai báo `sipoc-agent-architect` trong `subskills:`, cập nhật `<office_gateway>` và bảng `<trigger_routing>` (`DESIGN` / `CREATE`), giữ tổng số dòng `<= 100` (dưới trần `150`).
2. **`skills/skill/references/08_aaif_8_pillar_agent_builder_pipeline.md`:** Bổ sung `sipoc-agent-architect/` vào danh mục `subskills/` và nâng cấp `Trạm 1` dùng `S-I-P-O-C-Im-St-Mo`.
3. **`skills/skill/subskills/skill-reflection/SKILL.md`:** Bổ sung kiểm tra 4 điểm khóa (`Can Skip Human?`, `Output Ontology`, `St` Golden Eval, `Mo` Persistent Sink) vào Bước 1 và Bước 2.
4. **`offices/<AgentOffice>/JD.md` & `offices/<ParentOffice>/specs/<SUBAGENT_JD>.md`:** Giữ nguyên `version: "5.2.0"`, thêm `"sipoc-agent-architect"` vào `skills_owned:`.
5. **`skills/ai4all/SKILL.md`:** Thêm liên kết SSOT tới `../skill/subskills/sipoc-agent-architect/SKILL.md` trong `<knowledge_ssot>` và nâng cấp Bước 2 từ IPO 3 thành phần lên `S-I-P-O-C-Im-St-Mo` (`Full` hoặc `Compact`).
6. **`skills/ai4all/references/ipo_consultation_playbook.md`:** Nâng cấp bảng `Bước 1` thành bảng 8 trục `S-I-P-O-C-Im-St-Mo` kèm cột `Chế độ Full vs Compact`.
7. **`skills/ai4all/templates/consultation_blueprint.md`:** Nâng cấp Mục 2 sang khung bảng `S-I-P-O-C-Im-St-Mo` có mẫu cho cả `Full` và `Compact`.
8. **`docs/framework/README.md`:** Đăng ký đặc tả SSOT này và gói sub-skill dùng chung [`sipoc-agent-architect`](../../skills/skill/subskills/sipoc-agent-architect/SKILL.md).

## 4. CHECK

- **Gate 1 - Spec Audit:** `python <external-spec-auditor> spec docs/framework/SPEC_SIPOC_IMSTMO_METHODOLOGY.md --json` phải đạt `passed: true`.
- **Gate 2 - Strict Skill Lint:** Chạy `lint_skill_package.py --strict-v5` cho `skills/skill`, `skills/skill/subskills/sipoc-agent-architect`, `skills/skill/subskills/skill-reflection`, `skills/ai4all` và kiểm tra đồng bộ hai tệp `JD.md` -> `0 errors, 0 warnings`.
- **Gate 3 - Pytest Gate:** Chạy `python -m pytest -p no:asyncio skills/skill/scripts/tests/test_skill_audit_and_cli_gates.py` -> pass 100%, không skip/lỗi.
- **Gate 4 - Parity & Hygiene:** Chạy `run_audit.py parity skills/skill --json`, `run_audit.py parity skills/ai4all --json`, và `hygiene_runner.py audit-links` -> tất cả pass sạch sẽ.
