#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Khuôn mẫu Dynamic Workflow chuẩn Google Antigravity (`run_workflow` [Antigravity Native]).
ĐẶT TỆP TẠI: `<skill_dir>/workflows/<ten_workflow>.py` (KHÔNG đặt trong `scripts/` vì top-level `await`).

Khi cần tra cứu API mới nhất (`agent`, `parallel`, `pipeline`, `call_tool`, `trajectory`),
đọc builtin skill `run-workflow` của Antigravity — không sao chép tài liệu gốc vào gói Skill.
Khi chạy ngoài Antigravity (Claude Code hoặc hệ điều phối mã nguồn mở), thay `agent`/`parallel`
bằng `Claude Agent SDK` + `asyncio` hoặc `LangGraph`/`asyncio.TaskGroup` theo `OUTPUT_SCHEMA`.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

# Luôn ưu tiên Python của máy thay vì runtime tối giản tích hợp trong run_workflow [Antigravity Native]
python_exe = shutil.which("python") or sys.executable

target_path = args["target_path"]
mode = args.get("mode", "fanout")  # "fanout" (song song) | "chain" (chuỗi tuần tự truyền trạng thái)
helper_cli = args.get("helper_cli", ".agents/skills/<skill_name>/scripts/<cli_name>.py")

# JSON Schema cứng bắt buộc cho mọi nhánh đánh giá (chống văn xuôi tự do / ảo giác)
OUTPUT_SCHEMA = {
    "type": "object",
    "required": ["aspect", "verdict", "issues", "summary"],
    "properties": {
        "aspect": {"type": "string"},
        "verdict": {"type": "string", "enum": ["PASS", "REVISE"]},
        "summary": {"type": "string"},
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["file_path", "evidence_quote", "issue", "fix_hint"],
                "properties": {
                    "file_path": {"type": "string"},
                    "evidence_quote": {"type": "string"},
                    "issue": {"type": "string"},
                    "fix_hint": {"type": "string"},
                },
            },
        },
    },
}

phase("Phase 1: Deterministic Preflight (0-Token CLI)")
# Gọi CLI dự án qua subprocess (run_workflow không cho import module cục bộ)
preflight = subprocess.run(
    [python_exe, helper_cli, "--path", target_path, "--json"],
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
)
if preflight.returncode != 0 or not preflight.stdout.strip():
    raise RuntimeError(f"Preflight CLI failed (rc={preflight.returncode}): {preflight.stderr}")
preflight_data = json.loads(preflight.stdout)
log(f"Preflight OK for {target_path}")

phase("Phase 2: Cognitive Execution (Fan-Out or Isolated Chain)")
if mode == "chain":
    # Mẫu B: Chuỗi nối tiếp sạch ngữ cảnh, truyền tường minh kết quả Stage 1 sang Stage 2
    draft = await agent(
        role="Stage 1: Draft Specialist",
        prompt=f"Đọc `{target_path}` và lập bản nháp đầu ra cho nhiệm vụ.",
        schema=OUTPUT_SCHEMA,
        type_name="research",
        workspace="inherit",
    )
    critique = await agent(
        role="Stage 2: Independent Critic",
        prompt=(
            f"Đối tượng: `{target_path}`\n"
            f"Kết quả bản nháp từ Stage 1:\n{json.dumps(draft, ensure_ascii=False, indent=2)}\n\n"
            "Phản biện độc lập, chỉ ra lỗ hổng có bằng chứng và đề xuất phương án chốt."
        ),
        schema=OUTPUT_SCHEMA,
        type_name="code-reviewer",
        workspace="inherit",
    )
    results = [draft, critique]
else:
    # Mẫu A: Parallel Fan-Out (2-5 Single-Focus Subagents, mỗi nhánh soi đúng 1 khía cạnh hẹp)
    tasks = preflight_data.get("tasks", [])
    if not tasks:
        raise RuntimeError("Preflight CLI did not return non-empty 'tasks' list for fan-out.")
    results = await parallel(
        tasks,
        lambda item: agent(
            prompt=item["prompt"],
            schema=OUTPUT_SCHEMA,
            role=item["role"],
            type_name=item.get("type_name", "code-reviewer"),
            workspace="inherit",  # Chỉ đọc giữ "inherit"; sửa song song bắt buộc "branch" hoặc "share"
            model=item.get("model"),  # Dùng "flash" / "flash_lite" cho nhánh đơn giản số lượng lớn
        ),
    )

phase("Phase 3: Deterministic Verification & Aggregation (Code Verifier)")
tmp_fd, tmp_path = tempfile.mkstemp(prefix="workflow_results_", suffix=".json")
os.close(tmp_fd)
try:
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)

    verify_proc = subprocess.run(
        [python_exe, helper_cli, "--path", target_path, "--verify", tmp_path, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if not verify_proc.stdout.strip():
        raise RuntimeError(f"Verifier CLI failed (rc={verify_proc.returncode}): {verify_proc.stderr}")
    verified = json.loads(verify_proc.stdout)
finally:
    if os.path.exists(tmp_path):
        os.unlink(tmp_path)

log(f"Completed [{verified.get('final_verdict', 'DONE')}] with {len(results)} branch(es)")
print(json.dumps({"target_path": target_path, "mode": mode, "verified": verified}, ensure_ascii=False, indent=2))
