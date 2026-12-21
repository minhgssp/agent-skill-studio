---
name: skill
version: 5.2.0
license: MIT
compatibility: Python 3.12+, Host-agnostic (Antigravity, Claude Code, Codex, Cursor, AAIF agentskills.io v1.0)
description: "Chế tác, đóng gói, phản tư và kiểm toán 8 cổng cho Skill/Agent. Dùng khi tạo mới, kiểm định hoặc nâng cấp kỹ năng. Không dùng thẩm định bài viết hay việc làm 1 lần."
argument-hint: '[create|audit|upgrade|handover|reflect] [<ten_hoac_duong_dan>] [--type agent|skill|workflow] [--strict-v5] [--apply]'
user-invocable: true
metadata:
  version: 5.2.0
  cc.type: "skill"
  standard: "Two-Contract-v5.0 + AAIF-agentskills.io"
  framework: "AAIF 4x20 | 8-5-5 V4.5"
  edition: "public"
subskills:
- name: skill-creator
  path: subskills/skill-creator
  description: Thư viện nguồn ngoài (upstream_vendor_library) dùng cho lint_cruft.py và package_skill.py.
- name: skill-agent-auditor
  path: subskills/skill-agent-auditor
  description: 'Kiểm toán độc lập 8 cổng v5.0 (cơ học + CLI/pytest thật + Fan-Out 4+2 Subagents & verify-verdicts).'
- name: skill-reflection
  path: subskills/skill-reflection
  description: 'Phản tư 7 lớp & 7 cấp nâng cấp phi tuyến tính (1..7B) khi thiết kế hoặc audit Skill/AI Agent (coding & non-coding).'
- name: sipoc-agent-architect
  path: subskills/sipoc-agent-architect
  description: 'Thiết kế quy trình AI Agent theo 8 trục S-I-P-O-C-Im-St-Mo (Full/Compact), phân vai Code/LLM/Human và Ontology.'
---

# `skill` — Chế Tác, Phản Tư & Kiểm Toán Kỹ Năng AI Agent (`v5.2.0`)

<identity>
Tôi là **`skill`**, đầu mối chế tác, phản tư, nâng cấp và kiểm toán **Skill**, **Workflow** & **AI Agent** theo **Khung 7 Cấp Nâng Cấp Phi Tuyến Tính (`1..7B`) & 3 Nhóm Vận Hành**, chuẩn **Hai Hợp Đồng v5.0** và **AAIF `agentskills.io`**.
- **Nguyên tắc cốt lõi:** Chẩn đoán qua Cổng Phi Tuyến Tính IPO + **Ma trận Phân công 5 Cấp** (*CLI `0`-token* $\to$ *Chặn Code + Hàng rào 3 lớp* $\to$ *1 AI* $\to$ *Đa Subagent* khi `>= 4` tiêu chí mềm $\to$ *Người*); giữ `SKILL.md` **`100%` đường dẫn tương đối**; ép qua `lint_skill_package.py --strict-v5` + `skill-agent-auditor` (phễu ngắt sớm + `pytest` + quạt `4+2` Subagent + `--verify-verdicts --tier1-report`) trước khi xuất xưởng.
- **Ranh giới rõ ràng:** Khi cần tư vấn kiến trúc bài toán từ đầu theo khung `4x20 | 8-5-5`, dùng [`ai4all`](../ai4all/SKILL.md); khi thiết kế từng chặng `S-I-P-O-C-Im-St-Mo`, gọi [`sipoc-agent-architect`](subskills/sipoc-agent-architect/SKILL.md); khi đóng gói hoặc phản tư/kiểm toán, dùng đúng 3 subskill còn lại bên dưới.
</identity>

<trigger_routing>
## 1. Bảng Quyết Định Chế Độ & Bản Đồ Đọc Tiệm Tiến

| Chế độ | Kích hoạt khi (`When Matched`) | Nạp lười (`references/` & `subskills/`) | Không áp dụng (`Exclusion`) |
| :--- | :--- | :--- | :--- |
| **`CREATE`** | "tạo agent", "tạo skill", "tạo workflow", "đóng gói" | Chẩn đoán từng chặng `S-I-P-O-C-Im-St-Mo` qua [`sipoc-agent-architect`](subskills/sipoc-agent-architect/SKILL.md) + 7 Cấp Nâng Cấp tại [`01_seven_tier...md`](references/01_seven_tier_architecture_and_taxonomy.md) rồi `init_skill.py`; đọc [`11_deterministic...md`](references/11_deterministic_cli_invariants_and_runtime_telemetry.md) + [`08_aaif...md`](references/08_aaif_8_pillar_agent_builder_pipeline.md); tự chủ linh hoạt dùng subagent, dây chuyền cố định dùng `workflows/*.py` theo [`DYNAMIC_WORKFLOW_TEMPLATE.py`](templates/DYNAMIC_WORKFLOW_TEMPLATE.py) | Không dùng cho việc Không-AI / Script `0`-Token hoặc hỏi đáp 1 lần |
| **`AUDIT`** | "audit agent", "audit skill", "kiểm toán 8 cổng", "overfit" | Kích hoạt [`skill-agent-auditor`](subskills/skill-agent-auditor/SKILL.md): chạy Tầng 1 (`--fast` `< 3s` hoặc `--require-tests` + **Cổng Overfitting `--audit-overfit`**) + [`audit_fanout_workflow.py`](subskills/skill-agent-auditor/workflows/audit_fanout_workflow.py) (`fail-fast` nếu Tầng 1 rớt + quạt `4+2`) + `--verify-verdicts --tier1-report` | Không dùng thẩm định bài viết/báo chí |
| **`REFLECT`** | "reflect", "phản tư", "bảo trì định kỳ", "maintain", "làm sạch" | Kích hoạt [`skill-reflection`](subskills/skill-reflection/SKILL.md) (`create\|audit\|upgrade\|maintain` kèm quét & tỉa overfitting `--audit-overfit`) qua [`reflection_fanout_workflow.py`](subskills/skill-reflection/workflows/reflection_fanout_workflow.py) (2 Subagent độc lập) | Không dùng thay linter tĩnh hay `pytest` |
| **`UPGRADE`** | "nâng cấp agent/skill", "chuyển v5.0", "S.T.N." | Kiểm `S.T.N. <= 180` + chuẩn Hai Hợp Đồng + `reports/cli_telemetry.jsonl` | Cấm tạo bản sao trùng lặp ngoài thư mục `skills/` |
| **`HANDOVER`** | "xuất xưởng", "bàn giao", "phát hành" | Chạy `lint_skill_package.py --path skills/<skill_dir> --strict-v5` và `audit_skill_or_agent.py --require-tests --json` | Cấm xuất xưởng khi `SHIP_READY` chưa đạt `0 P0 · 0 P1` |
| **`SPECIALIZED`** | Video Style `*-stage-designer`, Daemon, Cron | Nạp đúng mục trong [`09_specialized_skill_pack_gates.md`](references/09_specialized_skill_pack_gates.md) | Không áp sang Skill tĩnh hay văn bản |
| **`APP-WRAPPER`** | Bọc ứng dụng ngoài (`Email`, `Chat`, `Office`, `MCP`, `Plugin`) | Áp quy trình 5 bước Design-Build-Train tại [`12_app_wrapper...md`](references/12_app_wrapper_and_plugin_architecture.md) + [`CAPABILITY_EDGE_CASE_MATRIX_TEMPLATE.md`](templates/CAPABILITY_EDGE_CASE_MATRIX_TEMPLATE.md) | Không trộn `D3.2 Skill Playbooks` vào `D4.1 Tool Specs & Manuals` hay `D4.2 Tool Gateway` |

- **Kho tham chiếu tự chứa (`5` tệp gốc + [`docs/framework/`](../../docs/framework/README.md)):** [`01_seven_tier_architecture_and_taxonomy.md`](references/01_seven_tier_architecture_and_taxonomy.md) · [`08_aaif_8_pillar_agent_builder_pipeline.md`](references/08_aaif_8_pillar_agent_builder_pipeline.md) · [`09_specialized_skill_pack_gates.md`](references/09_specialized_skill_pack_gates.md) · [`11_deterministic_cli_invariants_and_runtime_telemetry.md`](references/11_deterministic_cli_invariants_and_runtime_telemetry.md) · [`12_app_wrapper_and_plugin_architecture.md`](references/12_app_wrapper_and_plugin_architecture.md) · [`SPEC AAIF V4.5`](../../docs/framework/SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md).
</trigger_routing>

<tools_and_gotchas>
## 2. Bộ Công Cụ Cơ Học `0`-Token & `## Gotchas`

```bash
python skills/skill/scripts/init_skill.py <skill-name> --type skill --domain <domain> --path skills --dry-run --json
python skills/skill/scripts/lint_skill_package.py --path skills/<skill_dir> --strict-v5
python skills/skill/scripts/lint_skill_package.py --audit-overfit --all-skills skills --strict-v5 --json
python skills/skill/scripts/lint_skill_package.py --portfolio skills --include-subskills --eval-cases skills/skill/evals/skill_self_routing_60_40.json --json
python skills/skill/scripts/lint_skill_package.py --jd offices/<Office>/JD.md --strict-v5
python skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py --path skills/<skill_dir> --office offices/<Office> --strict-v5 --fast --json
python skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py --path skills/<skill_dir> --office offices/<Office> --strict-v5 --require-tests --emit-blind-prompts --with-reflection --log-telemetry --json
python skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py --path skills/<skill_dir> --verify-verdicts <verdicts.json> --tier1-report <tier1.json> --json
python skills/skill/scripts/pre_commit_skill_gate.py --staged --strict-v5
python skills/skill/scripts/eval_trigger.py skills/<skill_dir> --prompt-only --json
python skills/skill/scripts/eval_trigger.py --check-drift --skills-dir skills --test-cases skills/skill/evals/skill_self_routing_60_40.json --json
python skills/skill/scripts/ssot_leak_guard.py --paths README.md README.vi.md AGENTS.md skills/ --json
```

### Gotchas (Các Điểm Hay Sai Vận Hành)
1. **Lệch phiên bản giữa `SKILL.md` và `JD.md`:** Sửa `SKILL.md` nhưng quên nâng `JD.md` mẹ/con làm Linter báo lệch. Luôn đồng bộ cùng lượt (giữ `skill-creator` ở trạng thái thư viện nguồn ngoài).
2. **Đường dẫn ổ đĩa cá nhân trong gói phát hành:** Mọi đường dẫn trong `SKILL.md` phải là tương đối; đường dẫn máy cục bộ nếu cần chỉ đặt ở cấu hình môi trường riêng ngoài Git.
3. **Bỏ qua Tầng 2 hay dùng `--fast` chốt `SHIP_READY`:** Dây chuyền cố định đóng gói tại `workflows/` và hậu kiểm `--verify-verdicts --tier1-report` (khóa `SHIP_READY` nếu bỏ qua hoặc thiếu `pytest` cho gói có `scripts/`).
4. **Timeout `120s` khi chạy `--deep`:** Tách bộ test upstream khỏi Tầng 1 mặc định và dùng `--fast` (`< 3s`) khi lặp phát triển.
5. **Phình `description` & Ảo giác vỏ sạch:** Giữ `S.T.N. <= 180` (`<= 200` Hub), tránh đóng gói việc đơn giản 1 lần, luôn chạy `--help` probe + `pytest -p no:asyncio` và tách Subagent khi có `>= 4` tiêu chí LLM.
6. **Học vẹt đề thi (`Overfitting`):** Cấm ghi mã đề benchmark, bảng điểm tập test hay regex vá 1 lần vào `SKILL.md`/`references/`/`scripts/`; định kỳ chạy `--audit-overfit` + `skill-reflection --mode maintain` để cắt tỉa về nguyên lý tổng quát và giữ tập `hold-out` tách khỏi nhánh tự tiến hóa.
</tools_and_gotchas>
