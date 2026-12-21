#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dynamic Workflow cho run_workflow [Antigravity Native]: Chế độ Phản Tư 7 Lớp Độc Lập (/skill reflect).
- Phase 1: Chạy Tầng 1 cơ học + lấy 2 Single-Focus Reflection Prompts (--reflection-only)
- Phase 2: Ép gọi song song 2 Subagent Phản tư (Lớp 1-4 Xương sống vs Lớp 5-7 Vận hành & 5 Cấp) với workspace="inherit"
- Phase 3: Hậu kiểm trích dẫn nguyên văn và đối chiếu --tier1-report qua --verify-verdicts --min-aspects 2
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

python_exe = shutil.which("python") or sys.executable
skill_path = args["skill_path"]
office_path = args.get("office_path")
strict_v5 = bool(args.get("strict_v5", True))
require_tests = bool(args.get("require_tests", False))
log_telemetry = bool(args.get("log_telemetry", bool(office_path)))
auditor_cli = (
    "skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py"
    if os.path.isfile("skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py")
    else ".agents/skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py"
)

phase("Phase 1: Tier 1 Context & 2 Reflection Prompts")
cmd1 = [python_exe, auditor_cli, "--path", skill_path, "--emit-blind-prompts", "--reflection-only", "--json"]
if office_path:
    cmd1.extend(["--office", office_path])
if strict_v5:
    cmd1.append("--strict-v5")
if require_tests:
    cmd1.append("--require-tests")
if log_telemetry:
    cmd1.append("--log-telemetry")

proc1 = subprocess.run(cmd1, capture_output=True, text=True, encoding="utf-8", errors="replace")
if not proc1.stdout.strip():
    raise RuntimeError(f"Tier 1 reflection setup returned empty stdout (rc={proc1.returncode}): {proc1.stderr}")

tier1 = json.loads(proc1.stdout)
prompts = tier1.get("blind_judge_prompts", [])
schema = tier1.get("aspect_output_schema")
if tier1.get("circuit_breaker_triggered"):
    log(
        f"Circuit Breaker Tripped: stopping reflection before fan-out "
        f"(escalate_to={tier1.get('escalate_to', ['maintainer', 'owner'])})."
    )
    cb_payload = {
        "skill_path": skill_path,
        "office_path": office_path,
        "overall_verdict": "ITERATE_REQUIRED",
        "tier1_verdict": tier1.get("tier1_verdict"),
        "circuit_breaker_triggered": True,
        "escalate_to": tier1.get("escalate_to", ["maintainer", "owner"]),
        "error_hint": tier1.get("error_hint"),
        "fanout_skipped_reason": "circuit_breaker_tripped",
        "tier2_verified": None,
    }
    print(json.dumps(cb_payload, ensure_ascii=False, indent=2))
    sys.exit(0)
if len(prompts) != 2 or not schema:
    raise RuntimeError(f"Expected 2 reflection prompts and schema, got {len(prompts)}.")

phase("Phase 2: 2-Way Reflection Subagent Fan-Out")
verdicts = await parallel(
    prompts,
    lambda item: agent(
        prompt=item["prompt"],
        schema=schema,
        role=item["role"],
        type_name=item.get("type_name", "research"),
        workspace="inherit",
    ),
)

phase("Phase 3: Verify Reflection Evidence & Tier 1 Gate")
tmp_fd, tmp_path = tempfile.mkstemp(prefix="reflect_verdicts_", suffix=".json")
os.close(tmp_fd)
t1_fd, t1_path = tempfile.mkstemp(prefix="reflect_tier1_", suffix=".json")
os.close(t1_fd)
try:
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(verdicts, fh, ensure_ascii=False, indent=2)
    with open(t1_path, "w", encoding="utf-8") as fh:
        json.dump(tier1, fh, ensure_ascii=False, indent=2)
    cmd3 = [
        python_exe,
        auditor_cli,
        "--path",
        skill_path,
        "--verify-verdicts",
        tmp_path,
        "--tier1-report",
        t1_path,
        "--min-aspects",
        "2",
        "--json",
    ]
    if office_path:
        cmd3.extend(["--office", office_path])
    if log_telemetry:
        cmd3.append("--log-telemetry")
    proc3 = subprocess.run(cmd3, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not proc3.stdout.strip():
        raise RuntimeError(f"verify-verdicts returned empty stdout (rc={proc3.returncode}): {proc3.stderr}")
    verified = json.loads(proc3.stdout)
finally:
    if os.path.exists(tmp_path):
        os.unlink(tmp_path)
    if os.path.exists(t1_path):
        os.unlink(t1_path)

overall_verdict = (
    "SHIP_READY"
    if (tier1.get("tier1_verdict") == "PASS" and verified.get("final_verdict") == "SHIP_READY")
    else "ITERATE_REQUIRED"
)
payload = {
    "skill_path": skill_path,
    "office_path": office_path,
    "overall_verdict": overall_verdict,
    "tier1_verdict": tier1.get("tier1_verdict"),
    "reflection_verified": verified,
}
log(f"Reflection [{overall_verdict}]: P0={verified.get('total_p0')} | P1={verified.get('total_p1')} | unverified={verified.get('unverified_count')}")
print(json.dumps(payload, ensure_ascii=False, indent=2))
