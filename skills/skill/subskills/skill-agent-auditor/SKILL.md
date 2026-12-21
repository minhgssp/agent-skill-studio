---
name: skill-agent-auditor
version: "5.2.0"
user-invocable: false
license: "MIT"
compatibility: "Python 3.12+, Command Center Agentic OS, AAIF agentskills.io v1.0"
description: "Subskill ẩn kiểm định độc lập 8 cổng cơ học và 4+2 đặc vụ mù. Dùng khi thẩm định Skill/Agent trước bàn giao (/skill audit). Không dùng cho bài viết (/audit)."
argument-hint: "--path <skill_dir> [--office <office_dir>] [--strict-v5] [--fast|--deep] [--require-tests] [--emit-blind-prompts] [--with-reflection] [--reflection-only] [--verify-verdicts <json>] [--tier1-report <json>] [--json]"
metadata:
  cc.version: "5.2.0"
  cc.parent_skill: "skill"
  cc.aspects: "3,4,7A"
  cc.context: "fork"
---

# `skill-agent-auditor` — Kiểm Định Độc Lập 8 Cổng v5.2

<identity>
Subskill kiểm định chuyên sâu trực thuộc [`/skill`](../../SKILL.md) (``skill` builder`). Kết hợp quét cơ học `0`-token + chạy thử CLI/`pytest` (Tầng 1, có cờ `--fast` `< 3s` hoặc `--deep`), cổng **phễu ngắt sớm (*fail-fast*)** dừng trước Tầng 2 nếu Tầng 1 rớt `PASS`, và quạt song song `4+2` đặc vụ độc lập có JSON Schema cứng qua [`audit_fanout_workflow.py`](workflows/audit_fanout_workflow.py) (`[Antigravity Native]` `run_workflow`, chạy mặc định cho Agent Khía cạnh `5–6`, Khía cạnh `3–4` tác động hệ thống hoặc `--deep`), rồi dùng `--verify-verdicts --tier1-report` đối chiếu trích dẫn và trạng thái Tầng 1 trước khi chốt **`SHIP_READY`** hay **`ITERATE_REQUIRED`**.
</identity>

<trigger_routing>
## 1. Quy Trình Kiểm Định 2 Tầng Ép Cứng

- **Tầng 1 — Quét Cơ Học & Chạy Thử:** Chạy [`audit_skill_or_agent.py`](scripts/audit_skill_or_agent.py) đối chiếu [`audit_checklist_8_gates.md`](references/audit_checklist_8_gates.md) (gồm cả **Cổng Overfitting `--audit-overfit`** chặn rò mã đề & regex vá 1 lần, miễn trừ hợp lệ Khía cạnh 2/4), probe `--help` các CLI trong `scripts/`, chạy `pytest -p no:asyncio`, đọc `cli_telemetry.jsonl`, và xuất `blind_judge_prompts` (`--emit-blind-prompts`).
- **Tầng 2 — Phễu Ngắt Sớm + Fan-Out `4+2` + Hậu Kiểm Mã:** Gọi [`audit_fanout_workflow.py`](workflows/audit_fanout_workflow.py) qua `run_workflow` `[Antigravity Native]`: nếu Tầng 1 không đạt `PASS`, phễu ngắt sớm bỏ qua quạt Tầng 2 để tiết kiệm lượt chạy (có cờ `force_tier2=true` khi cần chấm sâu). Khi Tầng 1 đạt `PASS`, quạt `4+2` đặc vụ soi mỗi khía cạnh hẹp rồi chạy `--verify-verdicts --tier1-report` khóa `0 P0 · 0 P1 · unverified_count == 0`, `pytest` không bị bỏ qua cho gói có `scripts/`, và tổng hợp theo [`skill_agent_audit_scorecard_template.md`](templates/skill_agent_audit_scorecard_template.md).

## 2. Lệnh Chạy Chuẩn (Non-Interactive)

```bash
python skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py --path skills/<skill_dir> --office offices/<Office> --strict-v5 --fast --json
python skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py --path skills/<skill_dir> --office offices/<Office> --strict-v5 --require-tests --emit-blind-prompts --with-reflection --log-telemetry --json
python skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py --path skills/<skill_dir> --office offices/<Office> --verify-verdicts <verdicts.json> --tier1-report <tier1.json> --json
```

## Gotchas (Rào Chắn Kiểm Định)
1. **Không vừa đá bóng vừa thổi còi hay nhồi 8 cổng vào 1 AI:** Cấm tự chấm Tầng 2 hoặc gộp nhiều khía cạnh; luôn dùng `audit_fanout_workflow.py` + `--verify-verdicts --tier1-report`.
2. **Không dùng `--fast` để qua mặt cổng `SHIP_READY`:** Khi gói có `scripts/`, `--verify-verdicts --tier1-report` sẽ tự động bác bỏ `SHIP_READY` nếu `pytest_report.status == "skipped"`.
3. **Giữ `-p no:asyncio` & `ToDo.md` sạch `[x]`:** Mọi lệnh `pytest` trên Windows Python 3.12 đều cần `-p no:asyncio`; `ToDo.md` không được lẫn `[x]` trong mục việc đang mở.
</trigger_routing>
