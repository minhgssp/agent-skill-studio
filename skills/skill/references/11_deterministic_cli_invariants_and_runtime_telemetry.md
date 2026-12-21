# Chuẩn Hóa Ma Trận 5 Cấp, Subagent + Graph/Chain, Bất Biến Code & Telemetry (`11_deterministic_cli_invariants_and_runtime_telemetry.md`)

> **Mục đích:** Tiêu chuẩn kỹ thuật cho `/skill v5.0` khi thiết kế mới (`CREATE`), phản tư (`REFLECT`) và kiểm toán (`AUDIT`) cả Agent lập trình lẫn Agent vận hành phi lập trình (*Non-Coding Agents* như thẩm định, giải pháp, thư mục, slide, nội dung/video). Xem tổng quan 7 cấp nâng cấp tại [`01_seven_tier_architecture_and_taxonomy.md`](01_seven_tier_architecture_and_taxonomy.md).

---

## 1. Ma Trận Phân Công 5 Cấp (`CREATE` Trạm 1 & `AUDIT` Cổng 3)

Trước khi viết prompt hay `SKILL.md`, phân loại mọi bước trong quy trình qua đúng `5` cấp:

- **Cấp 1 — Máy / CLI (`0`-token):** Dành cho mọi thao tác lặp lại, tất định (quét tệp, đọc/ghi sổ, kiểm schema/UTF-8/AST, tính toán, đóng gói). Dùng script `argparse --json`; cấm để AI tự viết lệnh shell/script tại chỗ lặp đi lặp lại.
- **Cấp 2 — Chặn bằng Code (*Hard Invariants*):** Dành cho mọi ranh giới an toàn có **hành vi can thiệp không mong đợi** hoặc hậu kiểm bằng chứng (`--dry-run`, `manifest/rollback`, danh sách đích cho phép, kiểm trích dẫn nguyên văn của subagent). Cấm chỉ dặn bằng văn xuôi.
- **Cấp 3 — 1 AI đơn:** Dành cho hiểu ý định mơ hồ, tóm tắt, sáng tạo hoặc phân tích/đánh giá thông thường phạm vi hẹp (`<= 3` tiêu chí độc lập đồng thời, ngữ cảnh gọn). **Phân định ranh giới `k = 3` với Hành động 1 (Kiểm thử & Đánh giá):** riêng tác vụ chấm điểm/đánh giá tiêu chí mềm chỉ được chấm `<= 2` tiêu chí mềm mỗi lượt; khi gặp đúng `k = 3` tiêu chí mềm, **bắt buộc tách thành các lượt `<= 2` tiêu chí** hoặc quạt sang nhiều Subagent ở Cấp 4 (không chấm `3` tiêu chí mềm dồn trong `1` lượt).
- **Cấp 4 — Nhiều Subagent + Graph/Chain (`invoke_subagent` / `run_workflow` `[Antigravity Native]`):** Bắt buộc dùng khi tác vụ khó chặn cứng bằng code (sáng tạo, thẩm định đa chiều, thiết kế giải pháp, slide/video) **VÀ** có `>= 4` tiêu chí đánh giá LLM đồng thời dễ gây ảo giác nếu gộp chung `1` prompt (hoặc bài toán kiểm thử có `k = 3` tiêu chí mềm chọn phương án quạt song song thay vì chia lượt `<= 2`).
- **Cấp 5 — Người (*Human Gate*):** Dành cho quyết định chiến lược, biên chế Agent mới, chi phí/thương hiệu lớn, rủi ro `HIGH` hoặc bế tắc không tự phân giải; khai báo tường minh trong `must_escalate`.

### 1.1. Hai Mẫu Thiết Kế Cấp 4 Chống Ảo Giác (`Subagent + Graph/Chain Prompt`)
- **Mẫu A — Parallel Fan-Out (`2–5` Subagent Chuyên biệt + Code Verifier):**
  - Chia nhỏ quá trình đánh giá/kiểm toán thành `2–5` nhánh độc lập; mỗi subagent chỉ soi đúng `1` khía cạnh hẹp (chỉ truyền đường dẫn tệp + ràng buộc JSON Schema cứng bắt buộc có `file_path` và `evidence_quote` nguyên văn).
  - Đóng gói vào `workflows/*.py` chạy qua `run_workflow` `[Antigravity Native]` (`parallel(...)`, khuôn mẫu [`DYNAMIC_WORKFLOW_TEMPLATE.py`](../templates/DYNAMIC_WORKFLOW_TEMPLATE.py)), sau đó dùng code Python kiểm chứng lại trích dẫn trên đĩa (`--verify-verdicts --tier1-report`) và tự tính phán quyết cuối (`0 P0 · 0 P1`). Ở Khía cạnh 6, kết hợp thêm `6` cơ chế điều phối khóa bằng mã (phiếu khuôn cứng, bảng đen phân quyền ghi, phòng sạch chống thiên lệch, ngắt ngang đồng loạt `parallel()`, luật dừng `2–3` vòng phân biệt `P0`/`P1` vs `P2`, và tách vùng làm việc `workspace="share"`/`"branch"`).
- **Mẫu B — Isolated Prompt Chaining / Pipeline (`context: fork`):**
  - Tách các chặng nối tiếp sang phiên sạch ngữ cảnh (*Tạo nháp $\to$ Subagent Phản biện độc lập $\to$ Sửa theo phiếu lỗi $\to$ Subagent Nghiệm thu*) bằng chuỗi `await agent(...)` `[Antigravity Native]` truyền tường minh kết quả chặng trước cho chặng sau để triệt tiêu thiên kiến tự chấm.

### 1.2. Chọn Công Cụ Điều Phối (`invoke_subagent` vs `run_workflow` vs CLI `agy.exe`) `[Antigravity Native]`
- **`invoke_subagent` `[Antigravity Native]`:** AI chính cầm lái trong khung chat, trao đổi linh hoạt nhiều lượt (`send_message`), nhánh lỗi độc lập không hủy nhánh khác. Chọn khi giao `1` tác vụ đơn lẻ hoặc cần tương tác qua lại linh hoạt. (Ngoài Antigravity quy đổi sang đặc vụ con trong môi trường đích.)
- **`run_workflow` `[Antigravity Native]`:** Code Python cầm lái (`phase`, `parallel`, `pipeline`), ép cứng thứ tự bước, bắt buộc khớp JSON Schema, ngắt ngang đồng loạt (`fail-fast`) khi `1` nhánh lỗi, giữ khung chat chính gọn. Chọn cho dây chuyền cố định trong IDE có `>= 2` chặng nối tiếp hoặc quạt song song `2–5` nhánh. (Ngoài Antigravity dùng `--emit-blind-prompts` xuất JSON cho bộ điều phối Python/`asyncio` hoặc `claude agent sdk`.)
- **CLI Orchestrator (`agy.exe`) `[Antigravity Native]`:** Tiến trình chạy ngoài IDE qua trình lập lịch hệ điều hành/CI, cách ly thư mục chỉ-đọc. Chọn khi kiểm toán định kỳ hoặc chạy nền độc lập.

**5 Cạm bẫy vận hành khi đóng gói `workflows/*.py` cho `run_workflow` `[Antigravity Native]`:**
1. **Đặt tại `workflows/`, không đặt trong `scripts/`:** Script `run_workflow` dùng `await` ở cấp cao nhất — đặt trong `scripts/` sẽ bị `ast.parse` của `lint_skill_package.py` báo `SyntaxError`.
2. **Dùng `shutil.which("python") or sys.executable`:** Bên trong `run_workflow`, `sys.executable` là Python tối giản tích hợp (thiếu `pytest`, thư viện YAML); phải tìm Python của máy qua `shutil.which("python")` khi gọi CLI dự án.
3. **Không import module cục bộ & nạp đủ ngữ cảnh:** `run_workflow` không cho import module cục bộ (giao tiếp qua `subprocess` + JSON) và các agent con không nhìn thấy nhau hay nhìn thấy script — phải truyền đủ đường dẫn tệp và tiêu chí vào từng `prompt`.
4. **Cách ly `workspace` & tối ưu `model`:** Nhánh chỉ-đọc/kiểm toán dùng `workspace="inherit"`; nhánh song song cùng sửa mã nguồn bắt buộc dùng `workspace="branch"` hoặc `"share"`. Với nhánh đơn giản số lượng lớn, chọn mức `model` nhẹ (`"flash"` / `"flash_lite"`).
5. **Rào chắn quyền (`denied`) & Khóa tầng 1:** Bên trong `run_workflow` không bật được hộp thoại hỏi xác nhận người dùng (thao tác chưa cấp quyền sẽ bị từ chối). Khi chốt kết quả bằng `--verify-verdicts`, bắt buộc truyền kèm `--tier1-report` để khóa cửa: cấm `SHIP_READY` nếu Tầng 1 lỗi hoặc bỏ qua `pytest` cho gói có `scripts/`.

> **Con trỏ đọc lười (KHÔNG sao chép tài liệu gốc):** Khi bắt đầu viết script `run_workflow`, đọc trực tiếp builtin skill **`run-workflow`** của Antigravity để cập nhật cú pháp API (`agent`, `parallel`, `pipeline`, `call_tool`, `trajectory`); khi định nghĩa tệp custom subagent cố định (`.agents/agents/`), đọc builtin skill **`agy-customizations`**.

---

## 2. Chuẩn Bất Biến Khóa Cứng Bằng Code, Hàng Rào 3 Lớp & 3 Loại Cầu Chì (`Cổng 4`)

Khi Skill/Agent thuộc Cấp `4..7` có **hành vi can thiệp không mong đợi** (ghi/di chuyển tệp, sửa DB, gửi tin nhắn, xuất bản), CLI trong `scripts/` phải khóa cứng qua `4` lớp bảo vệ:
1. **Kiểm chứng năng lực thật (Vòng kiểm tra 1):** Chạy `pytest` trên `tmp_path` (`<= 5s`, `0` mock giả) và probe `--help` thật trước khi bàn giao.
2. **Xem thử không ghi đĩa & Duyệt bản nháp (Vòng kiểm tra 2):** Hỗ trợ `--dry-run` mô phỏng tác động trước khi ghi; hành động gửi/đăng ra ngoài đi qua máy trạng thái `DRAFT -> APPROVED -> EXECUTED` và kiểm tra danh sách đích cho phép ở tầng code.
3. **Khả năng hoàn lại khi làm sai & Chống bắn lặp:** Chặn ghi đè đích đã tồn tại trừ khi truyền `--force` (kèm sao lưu ra khu vực an toàn ngoài `skills/` và ghi `manifest.json` + lệnh `rollback`), đồng thời kiểm tra mã băm chống chạy trùng lặp (`idempotency`).
4. **Sổ lịch sử hành động & Lỗi tự sửa:** `0` lời gọi `input()`, hỗ trợ `--help` và `--json`, trả mã thoát khác `0` kèm hướng dẫn sửa ở `stderr` / JSON `error_hint`, và ghi nhật ký có cấu trúc.

### 2.1. Hàng Rào Đồng Bộ 3 Lớp (`Settings`/`Hooks` $\to$ Tệp $\to$ Hành Vi) & Tách 3 Ngăn Riêng Tư
- **Ánh xạ Xanh – Vàng – Đỏ vào `Settings` & `hooks.json` / `.claude/settings.json`:**
  - *Mức Xanh (Chỉ đọc / kiểm tra nội bộ):* Mở qua `allow` / `Tool Execution Policy` cục bộ.
  - *Mức Vàng (Tạo nháp / sửa bản sao cô lập):* Chặn đè tệp thật; ép ghi vào `Cho_Duyet/` hoặc `Thu_Nghiem/` và tự sao lưu sang `Backup/` qua `PreToolUse`.
  - *Mức Đỏ (Gửi email/tin nhắn thật, đẩy production, xóa tệp):* Khóa `ask`/`deny`, buộc giữ bản nháp (`Gmail Drafts` / `Cho_Duyet/`), chặn xóa cứng bằng chuyển hướng `Archive/`, và ghi `Nhat_Ky_Hanh_Dong.md` ở `PostToolUse`.
- **Tách bạch 3 ngăn riêng tư:** Chia riêng *Ngăn dùng chung* (gửi cả đội/`Plugin`), *Ngăn cá nhân/bí mật* (`~/.gemini/config/.mcp.env`, khóa SSH/IP thật) và *Ngăn tạm*; kiểm chứng bằng phép thử chạy sạch trên máy mới không lộ PII/đường dẫn cá nhân.

### 2.2. Phân Biệt 3 Loại Cầu Chì & Kỷ Luật Chống Lỗi Im Lặng
- **Cầu chì 0 — Công cụ tác động phụ ở Cấp 4 (`--dry-run` + Idempotency + Trần `3` lượt):** Mọi công cụ Cấp 4 có tác dụng phụ (ghi/xóa tệp, gọi API/DB ghi, gửi tin) phải chạy thử `--dry-run`, khóa chống bắn lặp (`idempotency` / hash), và gắn trần thử lại tối đa **`3` lượt** (`MAX_FIX_ROUNDS = 3`). Trình kiểm định `audit_skill_or_agent.py` duy trì trạng thái ngắt mạch bền vững ngay cả khi kỹ năng Cấp 4–5 chưa có Văn phòng Sống (`office_dir is None`), và chỉ cho phép `--reset-breaker` khi truyền `--approval-ref` đúng cấu trúc (`PROP-YYMMDD-NN`, `CEO-*`, `RM-*`, `DEC-*`, `APPROVAL-*`).
- **Cầu chì 1 — Cơ học hạ tầng (Cấp 5):** `Stop` hook / runner đếm lỗi hạ tầng liên tiếp; chạm ngưỡng **`3` lỗi** tự ngắt sang `Tam_Ngung` và ghi `Nhip_Chay_Tuan.md` (không thử lại vô hạn).
- **Cầu chì 2 — Đổi hướng tư duy + trần `/goal` (Cấp 6):** Giới hạn tối đa **`3` lượt đổi giả thuyết/chiến lược** khi gặp trở ngại; hết `3` lượt hoặc chạm trần phiên buộc dừng gọn, giữ bản nháp hiện có và báo điểm nghẽn cho người dùng.
- **Cầu chì 3 — Luật dừng vòng tròn + `Người chốt cuối` (Cấp 7):** Tranh luận phản biện giữa các AI tối đa **`2–3` vòng**, tách `P0`/`P1` bắt buộc sửa khỏi `P2` góp ý phụ; quá vòng giao duy nhất `1` `Người chốt cuối` quyết định.
- **Chống lỗi im lặng (*Anti-Silent-Failure*):** Cấm hoàn toàn tự ước lượng, nội suy hoặc lấy số liệu kỳ trước điền vào chỗ trống khi tệp nguồn thiếu hoặc lệnh lỗi. Khi hỏng nguồn: dừng nhánh, bật `Notifications` `[Antigravity Native]` và xuất **cảnh báo chủ động 3 ý** (*Thiếu dữ liệu nào / Ảnh hưởng gì / Bước người dùng cần bổ sung*).

### 2.3. Chuẩn Hạ Tầng & Bảng Trung Gian Cột Cứng Cho Cấp 5
- **Hạ tầng sát dữ liệu gốc & Model Selection:** Chọn runtime nằm cạnh dữ liệu gốc (máy trạm/`Sidecar`, đám mây kiểm soát quota, lai ghép hoặc máy riêng), phân tầng mô hình nhẹ (`flash`/`flash_lite`) cho lọc/tóm tắt thô và mô hình mạnh cho bước tổng hợp cuối; gắn rõ cấu hình `Scheduled Tasks`/`/automation` (`Keep computer awake`, `Run in background`, xác thực `Webhook` + múi giờ) hoặc `claude -p`.
- **Chia chặng bằng bảng trung gian cột cứng:** Khóa mọi phép đếm, cộng trừ và kiểm tra điều kiện vào `scripts/*.py` (`--stage 1/2`), xuất bảng trung gian cố định cột để AI chỉ đọc bảng sạch viết nhận định — **cấm bắt AI vừa nhẩm tính số liệu vừa viết văn trong cùng một lượt**.

---

## 3. Chuẩn Sa Bản Giả Lập (`Golden Fixture <= 5s`) & Nhật Ký Vận Hành (`Cổng 5 & 6`)

- **Bộ kiểm thử đi kèm gói (`scripts/tests/test_*.py`):** Mọi gói có `scripts/*.py` phải kèm smoke test trên `tmp_path` (`0` mock giả), chạy bằng `python -m pytest -p no:asyncio <skill_dir>/scripts/tests -q`. (Các gói Khía cạnh 2 thuần giao tiếp bằng lời không có công cụ ngoài được miễn phần này.)
- **Ép cứng kiểm toán 2 tầng (`4+2`):** `audit_skill_or_agent.py` chạy Tầng 1 (`lint` + `AST` + `pytest` + `--help` probe + `cli_telemetry.jsonl`; hoặc `--fast` `< 3s` lúc phát triển) rồi dùng `workflows/audit_fanout_workflow.py` (`run_workflow` `[Antigravity Native]`) chạy **`4+2` Single-Focus Subagents** (hoặc `reflection_fanout_workflow.py` chạy `2` nhánh phản tư độc lập) và hậu kiểm đối chiếu cả `--tier1-report` bằng `--verify-verdicts`.
- **Nhật ký vận hành (`reports/cli_telemetry.jsonl`):** Ghi JSONL nhẹ (`ts`, `skill`, `cmd`, `exit_code`, `duration_ms`, `dry_run`, `error_code`) tại Văn phòng Sống (tách riêng log quét hàng loạt của `pre_commit_skill_gate.py` sang `reports/skill_audit_ctl_audit.jsonl`) để làm căn cứ nâng cấp CLI và cập nhật `## Gotchas`.
