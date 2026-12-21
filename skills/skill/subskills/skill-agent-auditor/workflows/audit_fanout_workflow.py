#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dynamic Workflow cho run_workflow [Antigravity Native]: Kiểm toán Fan-Out 4+2 Subagent Chuyên biệt.
- Phase 1: Chạy Tầng 1 cơ học (audit_skill_or_agent.py --emit-blind-prompts --json)
- Phase 2: Ép gọi song song 4+2 Single-Focus Subagents với JSON Schema cứng (gọn 2 nhánh cho Tier 2 tĩnh trừ --deep)
- Phase 3: Dùng code Python (--verify-verdicts --tier1-report) hậu kiểm file_path + evidence_quote và chốt phán quyết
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
require_tests = bool(args.get("require_tests", True))
with_reflection = bool(args.get("with_reflection", True))
deep = bool(args.get("deep", False))
log_telemetry = bool(args.get("log_telemetry", bool(office_path)))
fix_round = int(args.get("fix_round", 1))

auditor_cli = (
    "skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py"
    if os.path.isfile("skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py")
    else ".agents/skills/skill/subskills/skill-agent-auditor/scripts/audit_skill_or_agent.py"
)

phase("Phase 1: Tier 1 Mechanical Audit & Prompt Generation")
cmd1 = [python_exe, auditor_cli, "--path", skill_path, "--emit-blind-prompts", "--fix-round", str(fix_round), "--json"]
if office_path:
    cmd1.extend(["--office", office_path])
if strict_v5:
    cmd1.append("--strict-v5")
if require_tests:
    cmd1.append("--require-tests")
if with_reflection or deep:
    cmd1.append("--with-reflection")
if deep:
    cmd1.append("--deep")
if log_telemetry:
    cmd1.append("--log-telemetry")

proc1 = subprocess.run(cmd1, capture_output=True, text=True, encoding="utf-8", errors="replace")
if not proc1.stdout.strip():
    raise RuntimeError(f"Tier 1 auditor returned empty stdout (rc={proc1.returncode}): {proc1.stderr}")

tier1 = json.loads(proc1.stdout)
prompts = tier1.get("blind_judge_prompts", [])
schema = tier1.get("aspect_output_schema")
skill_rep = tier1.get("skill_report", {})
force_tier2 = bool(args.get("force_tier2", False))

if tier1.get("circuit_breaker_triggered"):
    log(
        f"Circuit Breaker Tripped: stopping before fan-out "
        f"(escalate_to={tier1.get('escalate_to', ['maintainer', 'owner'])})."
    )
    cb_payload = {
        "skill_path": skill_path,
        "office_path": office_path,
        "overall_verdict": "ITERATE_REQUIRED",
        "tier1_verdict": tier1.get("tier1_verdict"),
        "tier1_errors": tier1.get("total_errors"),
        "circuit_breaker_triggered": True,
        "escalate_to": tier1.get("escalate_to", ["maintainer", "owner"]),
        "error_hint": tier1.get("error_hint"),
        "fanout_skipped_reason": "circuit_breaker_tripped",
        "tier2_verified": None,
    }
    print(json.dumps(cb_payload, ensure_ascii=False, indent=2))
    sys.exit(0)

if tier1.get("tier1_verdict") != "PASS" and not force_tier2:
    log(
        f"Fail-Fast Gate: Tier 1 [{tier1.get('tier1_verdict')}] with {tier1.get('total_errors')} error(s); "
        "skipping Phase 2 subagent fan-out (set force_tier2=true to override)."
    )
    fail_fast_payload = {
        "skill_path": skill_path,
        "office_path": office_path,
        "overall_verdict": "ITERATE_REQUIRED",
        "tier1_verdict": tier1.get("tier1_verdict"),
        "tier1_errors": tier1.get("total_errors"),
        "fanout_skipped_reason": "fail_fast_tier1_failed",
        "tier2_verified": None,
    }
    print(json.dumps(fail_fast_payload, ensure_ascii=False, indent=2))
    sys.exit(0)

if not prompts or not schema:
    raise RuntimeError("Tier 1 auditor did not emit blind_judge_prompts or aspect_output_schema.")

detected_aspects = set(skill_rep.get("build_aspects_detected") or [])
is_agent_6_7 = bool(office_path) or bool(detected_aspects & {6, 7})
is_aspect3_static = bool(skill_rep.get("is_aspect3_speak_only", skill_rep.get("is_aspect2_speak_only", skill_rep.get("is_tier2_speak_only")))) and not office_path
has_system_impact = bool(tier1.get("has_system_impact_signals", skill_rep.get("has_system_impact_signals", False)))
is_readonly_aspect4_5 = (not is_agent_6_7) and bool(detected_aspects & {4, 5}) and (not has_system_impact)
if (is_aspect3_static or is_readonly_aspect4_5) and not deep:
    prompts = [p for p in prompts if p.get("aspect") in ("routing_and_contract", "5tier_allocation_and_graph")]

log(
    f"Tier 1 [{tier1['tier1_verdict']}]: aspects={skill_rep.get('build_aspects_detected')}, errors={tier1['total_errors']}, "
    f"warnings={tier1['total_warnings']}, pytest={tier1['pytest_report']['status']}, "
    f"fanout_agents={len(prompts)}"
)

phase("Phase 2: Single-Focus Subagent Fan-Out")
verdicts = await parallel(
    prompts,
    lambda item: agent(
        prompt=item["prompt"],
        schema=schema,
        role=item["role"],
        type_name=item.get("type_name", "code-reviewer"),
    ),
)

phase("Phase 3: Code Evidence Verification & Final Verdict")
tmp_fd, tmp_path = tempfile.mkstemp(prefix="audit_verdicts_", suffix=".json")
os.close(tmp_fd)
t1_fd, t1_path = tempfile.mkstemp(prefix="audit_tier1_", suffix=".json")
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
        str(len(prompts)),
        "--fix-round",
        str(fix_round),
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

final_payload = {
    "skill_path": skill_path,
    "office_path": office_path,
    "target_skill": tier1.get("target_skill"),
    "target_office": tier1.get("target_office"),
    "strict_v5": bool(tier1.get("strict_v5", strict_v5)),
    "overall_verdict": overall_verdict,
    "tier1_verdict": tier1.get("tier1_verdict"),
    "tier1_errors": tier1.get("total_errors"),
    "pytest_report": tier1.get("pytest_report"),
    "tier2_verified": verified,
}
log(
    f"Overall [{overall_verdict}]: tier1={tier1.get('tier1_verdict')} | "
    f"tier2={verified.get('final_verdict')} | P0={verified.get('total_p0')} | "
    f"P1={verified.get('total_p1')} | P2={verified.get('total_p2')} | "
    f"unverified={verified.get('unverified_count')}"
)
print(json.dumps(final_payload, ensure_ascii=False, indent=2))
