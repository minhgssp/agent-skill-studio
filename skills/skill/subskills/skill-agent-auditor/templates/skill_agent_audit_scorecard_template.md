# Phiếu Điểm Kiểm Định 8 Cổng — `skill-agent-auditor` v5.0

- **Đối tượng kiểm định:** `<skill_or_agent_name>` (`<path>`)
- **Văn phòng Sống (nếu là AI Agent):** `<office_path_or_N/A>`
- **Ngày kiểm toán:** `YYYY-MM-DD`
- **Phán quyết cuối cùng:** `[SHIP_READY | ITERATE_REQUIRED]`

## 1. Bảng Chấm Điểm 8 Cổng (Fan-Out `4+2` Single-Focus Subagents)

| Cổng | Hạng mục | Cơ chế chấm | Điểm / Trạng thái | Bằng chứng & Ghi chú (`P0`/`P1`/`P2`) |
| :-: | :--- | :--- | :---: | :--- |
| **1** | Định danh, S.T.N. & Ngân sách `<skills>` | Tầng 1 + Aspect #1 | `[PASS/FAIL]` | `desc_len=...`, `evicted=...` |
| **2** | Hợp đồng `SKILL.md ↔ JD.md` & 5 Hồ sơ | Tầng 1 + Aspect #1 | `[PASS/FAIL/N/A]` | `Memory.md=... dòng`, `ToDo.md=...`, `JD.md=... dòng` |
| **3** | Ma trận 5 Cấp, Subagent/Graph & CLI tĩnh | Tầng 1 + Aspect #2 | `[PASS/FAIL]` | `cli_broken=...`, `probe_failed=...` |
| **4** | Hard Invariants, Harness & Circuit Breaker | Aspect #3 (`hard_invariants`) | `[PASS/FAIL]` | `--dry-run`, `--force`, `idempotency` |
| **5** | Ngữ cảnh `<= 150` dòng, `depth=1`, Telemetry | Tầng 1 + Aspect #1/#4 | `[PASS/FAIL]` | `lines=...`, `telemetry=...` |
| **6** | Bằng chứng thực nghiệm (`pytest` thật / `Eval`) | Tầng 1 + Aspect #4 | `[PASS/FAIL]` | `pytest_status=...`, `test_files=...` |
| **7** | Gói Trắng Khả chuyển (`0` PII, `0` Secret) | Tầng 1 + Aspect #1 | `[PASS/FAIL]` | — |
| **8** | Fan-Out `4+2` Subagents & `--verify-verdicts` | `audit_fanout_workflow.py` | `[SHIP_READY/ITERATE_REQUIRED]` | `P0=0, P1=0, unverified=0` |

## 2. Danh Sách Lỗi Cần Khắc Phục (Nếu `ITERATE_REQUIRED`)
- *(Liệt kê kèm `file_path` thật và `evidence_quote` nguyên văn `>= 12` ký tự theo mức độ `P0` / `P1` / `P2`)*
