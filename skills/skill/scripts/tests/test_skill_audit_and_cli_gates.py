#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bộ kiểm thử thực nghiệm (tmp_path + gói thật, 0 mock giả) cho các cổng mới của /skill:
- Kiểm tra đường dẫn CLI trong khối mã SKILL.md (workspace-root vs skill-relative vs broken)
- Phân tích tĩnh AST trên scripts/*.py (SyntaxError & lời gọi input() thật, 0 false positive)
- Thực thi pytest -p no:asyncio + probe --help + runtime telemetry trong audit_skill_or_agent.py
- Kiểm định chính gói /skill và subskill skill-reflection ở chế độ --strict-v5
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = SKILL_DIR / "scripts"
AUDITOR_SCRIPTS_DIR = SKILL_DIR / "subskills" / "skill-agent-auditor" / "scripts"

for p in (str(SCRIPTS_DIR), str(AUDITOR_SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import audit_skill_or_agent as auditor  # noqa: E402
import init_skill as init_sk  # noqa: E402
import lint_skill_package as lsp  # noqa: E402
import pre_commit_skill_gate as pcgate  # noqa: E402


def _make_demo_skill(
    tmp_path: Path,
    cli_cmd: str = "python .agents/skills/demo/scripts/cli.py --help",
    script_body: str = (
        "import argparse\n"
        "p = argparse.ArgumentParser()\n"
        "p.add_argument('--json', action='store_true')\n"
        "p.add_argument('--dry-run', action='store_true')\n"
        "if __name__ == '__main__':\n"
        "    p.parse_args()\n"
    ),
    test_body: str | None = "def test_ok():\n    assert 1 + 1 == 2\n",
) -> Path:
    ws_root = tmp_path / "ws"
    (ws_root / ".agents" / "skills").mkdir(parents=True, exist_ok=True)
    skill_dir = ws_root / ".agents" / "skills" / "demo"
    (skill_dir / "scripts" / "tests").mkdir(parents=True, exist_ok=True)
    (skill_dir / "references").mkdir(parents=True, exist_ok=True)
    (skill_dir / "references" / "01_guide.md").write_text("# Guide\n", encoding="utf-8")

    skill_md = (
        "---\n"
        "name: demo\n"
        "version: 5.0.0\n"
        "description: \"Kỹ năng demo kiểm định cơ học. Dùng khi thử nghiệm. Không dùng cho sản xuất.\"\n"
        "argument-hint: \"[--dry-run] [--json]\"\n"
        "metadata:\n"
        "  cc.version: 5.0.0\n"
        "---\n\n"
        "# Demo Skill\n\n"
        "<identity>\nDemo\n</identity>\n\n"
        "<trigger_routing>\n"
        f"Xem [01_guide.md](references/01_guide.md)\n\n"
        "```bash\n"
        f"{cli_cmd}\n"
        "```\n"
        "</trigger_routing>\n\n"
        "## Gotchas\n"
        "1. Khong bo qua test.\n"
    )
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
    (skill_dir / "scripts" / "cli.py").write_text(script_body, encoding="utf-8")
    if test_body is not None:
        (skill_dir / "scripts" / "tests" / "test_cli.py").write_text(test_body, encoding="utf-8")
    return skill_dir


def test_linter_catches_broken_cli_path_in_codeblock(tmp_path: Path):
    skill_dir = _make_demo_skill(tmp_path, cli_cmd="python .agents/skills/demo/scripts/missing.py --json")
    linter = lsp.SkillLinter(str(skill_dir), strict_v5=True)
    ok = linter.lint_all(quiet=True)
    assert not ok
    assert any("[CLI Broken]" in e and "missing.py" in e for e in linter.errors)


def test_linter_warns_skill_relative_cli_path(tmp_path: Path):
    skill_dir = _make_demo_skill(tmp_path, cli_cmd="python scripts/cli.py --json")
    linter = lsp.SkillLinter(str(skill_dir), strict_v5=True)
    ok = linter.lint_all(quiet=True)
    assert ok
    assert any("[CLI Path]" in w and "scripts/cli.py" in w for w in linter.warnings)


def test_linter_ast_detects_syntax_error_and_real_input_only(tmp_path: Path):
    # 1. Docstring/comment chứa chữ input() không được báo lỗi
    skill_doc = _make_demo_skill(
        tmp_path / "doc_only",
        script_body=(
            '"""Khong bao gio goi input() trong CLI."""\n'
            "# Tranh dung input() cho y/n\n"
            "import argparse\n"
            "p = argparse.ArgumentParser()\n"
            "if __name__ == '__main__':\n"
            "    p.parse_args()\n"
        ),
    )
    linter_doc = lsp.SkillLinter(str(skill_doc), strict_v5=True)
    assert linter_doc.lint_all(quiet=True)
    assert linter_doc.cli_telemetry["interactive_inputs"] == 0

    # 2. Lời gọi input() thật phải bị bắt ở --strict-v5
    skill_inp = _make_demo_skill(
        tmp_path / "real_input",
        script_body="ans = input('Continue? ')\n",
    )
    linter_inp = lsp.SkillLinter(str(skill_inp), strict_v5=True)
    assert not linter_inp.lint_all(quiet=True)
    assert linter_inp.cli_telemetry["interactive_inputs"] == 1
    assert any("[Non-Interactive CLI]" in e for e in linter_inp.errors)

    # 3. Lỗi cú pháp Python phải bị bắt
    skill_syn = _make_demo_skill(
        tmp_path / "syntax_err",
        script_body="def broken(:\n    pass\n",
    )
    linter_syn = lsp.SkillLinter(str(skill_syn), strict_v5=True)
    assert not linter_syn.lint_all(quiet=True)
    assert linter_syn.cli_telemetry["syntax_errors"] == 1
    assert any("[CLI Syntax]" in e for e in linter_syn.errors)


def test_auditor_runs_real_pytest_and_require_tests_gate(tmp_path: Path):
    skill_dir = _make_demo_skill(tmp_path / "pass_case")
    res_pass = auditor.run_audit(skill_dir, None, strict_v5=True, emit_blind_prompts=False, require_tests=True)
    assert res_pass["tier1_verdict"] == "PASS"
    assert res_pass["pytest_report"]["status"] == "passed"

    # Sửa test thành fail -> FAIL
    (skill_dir / "scripts" / "tests" / "test_cli.py").write_text("def test_fail():\n    assert False\n", encoding="utf-8")
    res_fail = auditor.run_audit(skill_dir, None, strict_v5=True, emit_blind_prompts=False, require_tests=True)
    assert res_fail["tier1_verdict"] == "FAIL"
    assert res_fail["pytest_report"]["status"] == "failed"
    assert res_fail["gate6_errors"]

    # Xóa file test -> require_tests=False vẫn PASS, require_tests=True phải FAIL
    (skill_dir / "scripts" / "tests" / "test_cli.py").unlink()
    res_opt = auditor.run_audit(skill_dir, None, strict_v5=True, emit_blind_prompts=False, require_tests=False)
    assert res_opt["tier1_verdict"] == "PASS"
    assert res_opt["pytest_report"]["status"] == "missing"

    res_req = auditor.run_audit(skill_dir, None, strict_v5=True, emit_blind_prompts=False, require_tests=True)
    assert res_req["tier1_verdict"] == "FAIL"
    assert any("Missing Tests" in e for e in res_req["gate6_errors"])


def test_auditor_cli_help_probe_catches_broken_import(tmp_path: Path):
    skill_dir = _make_demo_skill(
        tmp_path,
        script_body="import non_existent_pkg_xyz_999\n",
    )
    res = auditor.run_audit(skill_dir, None, strict_v5=True, emit_blind_prompts=False, require_tests=True)
    assert res["tier1_verdict"] == "FAIL"
    assert res["cli_help_probe"]["status"] == "failed"
    assert len(res["cli_help_probe"]["failed"]) == 1
    assert res["cli_probe_errors"]


def test_auditor_reads_runtime_telemetry_and_emits_reflection_prompt(tmp_path: Path):
    skill_dir = _make_demo_skill(tmp_path)
    office_dir = tmp_path / "office"
    (office_dir / "reports").mkdir(parents=True, exist_ok=True)
    (office_dir / "Memory.md").write_text("# Memory\n1. OK\n", encoding="utf-8")
    (office_dir / "ToDo.md").write_text("# ToDo\n- [ ] Task\n", encoding="utf-8")
    (office_dir / "handoff.md").write_text("# Handoff\n", encoding="utf-8")
    (office_dir / "JD.md").write_text(
        "---\n"
        "id: DOC-TEST\nagent_id: T-01\nalias: '@Test'\ntitle: 'Test'\ndomain: '01'\nstatus: active\nversion: '5.0.0'\n"
        "---\n"
        "<identity>\nTest\n</identity>\n"
        "<autonomy_scope>\ncan_decide: [a]\nmust_escalate: [b]\n</autonomy_scope>\n"
        "<tool_bag>\ncli\n</tool_bag>\n"
        "<interaction_contract>\nnhận/bàn giao\n</interaction_contract>\n"
        "<environment_and_paths>\nlocal\n</environment_and_paths>\n"
        "<wakeup_and_schedule>\non-demand\n</wakeup_and_schedule>\n",
        encoding="utf-8",
    )
    telemetry_lines = [
        json.dumps({"ts": "2026-12-08T10:00:00", "skill": "demo", "cmd": "scan", "exit_code": 0, "duration_ms": 20, "error_code": None}),
        json.dumps({"ts": "2026-12-08T10:01:00", "skill": "demo", "cmd": "move", "exit_code": 2, "duration_ms": 15, "error_code": "DEST_EXISTS"}),
        json.dumps({"ts": "2026-12-08T10:02:00", "skill": "demo", "cmd": "scan", "exit_code": 0, "duration_ms": 18, "error_code": None}),
    ]
    (office_dir / "reports" / "cli_telemetry.jsonl").write_text("\n".join(telemetry_lines) + "\n", encoding="utf-8")

    res = auditor.run_audit(
        skill_dir,
        office_dir,
        strict_v5=True,
        emit_blind_prompts=True,
        run_tests=False,
        probe_cli=False,
        with_reflection=True,
    )
    assert res["runtime_telemetry"]["status"] == "ok"
    assert res["runtime_telemetry"]["total_runs"] == 3
    assert res["runtime_telemetry"]["error_runs"] == 1
    assert res["runtime_telemetry"]["top_failed_commands"][0]["cmd"] == "move"
    assert "aspect_output_schema" in res
    assert len(res["blind_judge_prompts"]) == 6
    assert res["blind_judge_prompts"][4]["judge_id"] == "reflection_layers_1_to_4_spine"
    assert res["blind_judge_prompts"][5]["judge_id"] == "reflection_layers_5_to_7_runtime"

    res_refl_only = auditor.run_audit(
        skill_dir,
        office_dir,
        strict_v5=True,
        emit_blind_prompts=True,
        run_tests=False,
        probe_cli=False,
        reflection_only=True,
    )
    assert len(res_refl_only["blind_judge_prompts"]) == 2


def test_self_package_strict_v5_clean(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    for target in (
        SKILL_DIR,
        SKILL_DIR / "subskills" / "skill-reflection",
        SKILL_DIR / "subskills" / "skill-agent-auditor",
    ):
        linter = lsp.SkillLinter(str(target), strict_v5=True)
        assert linter.lint_all(quiet=True), f"Lint errors in {target.name}: {linter.errors}"
    self_rep = lsp.SkillLinter(str(SKILL_DIR), strict_v5=True)
    self_rep.lint_all(quiet=True)
    assert self_rep.cli_telemetry["skill_scripts_test_files"] >= 1


def test_init_skill_dry_run_and_overwrite_guard(tmp_path: Path):
    import pytest

    # 1. --dry-run không tạo tệp thật trên đĩa
    target = init_sk.init_skill("demo-new", domain="ops", parent_path=str(tmp_path), dry_run=True, as_json=True)
    assert not target.exists()

    # 2. Tạo thật thành công và đạt chuẩn SkillLinter --strict-v5
    created = init_sk.init_skill("demo-new", domain="ops", parent_path=str(tmp_path), as_json=True)
    assert (created / "SKILL.md").is_file()
    linter_created = lsp.SkillLinter(str(created), strict_v5=True)
    assert linter_created.lint_all(quiet=True), f"init_skill failed strict-v5: {linter_created.errors}"

    # 3. Chặn ghi đè khi thiếu --force
    with pytest.raises(SystemExit) as exc_info:
        init_sk.init_skill("demo-new", domain="ops", parent_path=str(tmp_path), as_json=True)
    assert exc_info.value.code == 1

    # 4. --force cho phép ghi đè và tạo bản sao lưu 0-Delete ngoài .agents/skills/ kèm manifest.json
    overwritten = init_sk.init_skill("demo-new", domain="ops", parent_path=str(tmp_path), force=True, as_json=True)
    assert (overwritten / "SKILL.md").is_file()
    bak_entries = list((tmp_path / "_skill_init_backups").glob("demo-new_*"))
    assert bak_entries and (bak_entries[0] / "manifest.json").is_file()
    assert not list(tmp_path.glob(".demo-new.bak_*"))

    # 4b. Khi target nằm trong <ws_root>/.agents/skills/, bất kỳ skill nào (kể cả không thuộc 25 official) bị chặn khi thiếu --verified-report; có --verified-report lưu về Archive/Quarantine/skill_init_backups/
    ws_bak = tmp_path / "ws_bak"
    skills_bak_root = ws_bak / ".agents" / "skills"
    skills_bak_root.mkdir(parents=True, exist_ok=True)
    demo_ws_dir = init_sk.init_skill("demo-ws", domain="ops", parent_path=str(skills_bak_root), as_json=True)
    with pytest.raises(SystemExit) as exc_ws_block:
        init_sk.init_skill("demo-ws", domain="ops", parent_path=str(skills_bak_root), force=True, as_json=True)
    assert exc_ws_block.value.code == 1
    rep_t1_only = tmp_path / "demo_ws_t1_only.json"
    rep_t1_only.write_text(
        json.dumps({"target_skill": str(demo_ws_dir), "tier1_verdict": "PASS", "skill_report": {"strict_v5": True}, "pytest_report": {"status": "missing"}}),
        encoding="utf-8",
    )
    assert not init_sk._validate_verified_report(str(rep_t1_only), "demo-ws", demo_ws_dir)[0]
    rep_demo_ws = tmp_path / "demo_ws_pass.json"
    rep_demo_ws.write_text(
        json.dumps({
            "target_skill": str(demo_ws_dir),
            "tier1_verdict": "PASS",
            "strict_v5": True,
            "overall_verdict": "SHIP_READY",
            "tier2_verified": {"final_verdict": "SHIP_READY", "tier1_gate_failures": []},
        }),
        encoding="utf-8",
    )
    init_sk.init_skill("demo-ws", domain="ops", parent_path=str(skills_bak_root), force=True, verified_report=str(rep_demo_ws), as_json=True)
    ws_bak_entries = list((ws_bak / "Archive" / "Quarantine" / "skill_init_backups").glob("demo-ws_*"))
    assert ws_bak_entries and (ws_bak_entries[0] / "manifest.json").is_file()
    assert not list(skills_bak_root.glob(".demo-ws.bak_*"))

    # 4c. Mở rộng is_core_prod_overwrite sang workspace_hub/shared_skills/ và chặn bare SHIP_READY kể cả gói không script
    vault_bak_root = ws_bak / "workspace_hub" / "shared_skills"
    vault_bak_root.mkdir(parents=True, exist_ok=True)
    vault_ws_dir = init_sk.init_skill("custom-vault-sk", domain="ops", parent_path=str(vault_bak_root), as_json=True)
    with pytest.raises(SystemExit) as exc_vault_block:
        init_sk.init_skill("custom-vault-sk", domain="ops", parent_path=str(vault_bak_root), force=True, as_json=True)
    assert exc_vault_block.value.code == 1
    rep_bare_ship = tmp_path / "vault_bare_ship.json"
    rep_bare_ship.write_text(json.dumps({"target_skill": str(vault_ws_dir), "overall_verdict": "SHIP_READY"}), encoding="utf-8")
    assert not init_sk._validate_verified_report(str(rep_bare_ship), "custom-vault-sk", vault_ws_dir)[0]
    rep_vault_ws = tmp_path / "vault_ws_pass.json"
    rep_vault_ws.write_text(
        json.dumps({
            "target_skill": str(vault_ws_dir),
            "tier1_verdict": "PASS",
            "strict_v5": True,
            "overall_verdict": "SHIP_READY",
            "tier2_verified": {"final_verdict": "SHIP_READY", "tier1_gate_failures": []},
        }),
        encoding="utf-8",
    )
    init_sk.init_skill("custom-vault-sk", domain="ops", parent_path=str(vault_bak_root), force=True, verified_report=str(rep_vault_ws), as_json=True)
    assert list((ws_bak / "Archive" / "Quarantine" / "skill_init_backups").glob("custom-vault-sk_*/manifest.json"))

    # 5. Chặn path traversal trong skill_name
    with pytest.raises(SystemExit) as exc_trav:
        init_sk.init_skill("../evil", domain="ops", parent_path=str(tmp_path), as_json=True)
    assert exc_trav.value.code == 1

    # 6. --type agent --office khởi tạo Hai Hợp Đồng + 5 hồ sơ Văn phòng Sống đạt strict-v5
    agent_parent = tmp_path / "ws_agent" / ".agents" / "skills"
    agent_parent.mkdir(parents=True, exist_ok=True)
    office_target = tmp_path / "ws_agent" / "workspace_ops" / "offices" / "Agent_SampleOps"
    agent_dir = init_sk.init_skill(
        "sample-ops",
        domain="ops",
        parent_path=str(agent_parent),
        as_json=True,
        skill_type="agent",
        office_path=str(office_target),
    )
    audit_res = auditor.run_audit(
        agent_dir,
        office_target,
        strict_v5=True,
        emit_blind_prompts=False,
        run_tests=False,
        probe_cli=False,
    )
    assert audit_res["tier1_verdict"] == "PASS", f"Agent scaffold failed strict-v5: {audit_res['skill_report']['error_messages']} | {audit_res['office_report']['errors']}"

    # 7. --prompt-only --json xuất JSON sạch và --with-llm fail-fast không tạo rác khi agy không có trên PATH
    import os
    import subprocess

    init_script = SKILL_DIR / "scripts" / "init_skill.py"
    proc_po = subprocess.run(
        [sys.executable, str(init_script), "prompt-demo", "--path", str(tmp_path), "--prompt-only", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_po.returncode == 0
    po_json = json.loads(proc_po.stdout)
    assert po_json["status"] == "prompt_only"

    clean_env = dict(os.environ)
    clean_env["PATH"] = ""
    proc_llm_fail = subprocess.run(
        [sys.executable, str(init_script), "llm-fail-demo", "--path", str(tmp_path), "--with-llm", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=clean_env,
    )
    assert proc_llm_fail.returncode == 2
    assert not (tmp_path / "llm-fail-demo").exists()
    fail_json = json.loads(proc_llm_fail.stdout)
    assert fail_json["status"] == "error"


def test_pre_commit_skill_gate_catches_bom_oversized_and_secret(tmp_path: Path):
    agents_md = tmp_path / "AGENTS.md"
    agents_md.write_bytes(b"a" * 8200)
    bom_md = tmp_path / "notes.md"
    bom_md.write_bytes(b"\xef\xbb\xbf# Xin chao\n")
    secret_py = tmp_path / "leak.py"
    fake_gh_token = "ghp_" + ("1234567890abcdef" * 2)
    secret_py.write_text(f"TOKEN = '{fake_gh_token}'\n", encoding="utf-8")

    res = pcgate.validate_files([agents_md, bom_md, secret_py], strict_v5=True)
    assert not res["passed"]
    joined = "\n".join(res["errors"])
    assert "exceeds 8 KB" in joined
    assert "UTF-8 BOM" in joined
    assert "Secret leak risk" in joined

    clean_md = tmp_path / "clean.md"
    clean_md.write_text("# Sạch UTF-8\n", encoding="utf-8")
    res_ok = pcgate.validate_files([clean_md], strict_v5=True)
    assert res_ok["passed"]

    # Kiểm tra 0-Delete Guard trên tệp bị xóa trong .agents/skills/
    deleted_skill = Path("c:/workspace_root/.agents/skills/fake/SKILL.md")
    res_del = pcgate.validate_files([], strict_v5=True, deleted_files=[deleted_skill])
    assert not res_del["passed"]
    assert any("0-Delete Guard" in e for e in res_del["errors"])


def test_living_office_golden_fixture_catches_todo_done_and_memory_bloat(tmp_path: Path):
    office_dir = tmp_path / "bad_office"
    (office_dir / "reports").mkdir(parents=True, exist_ok=True)
    (office_dir / "Memory.md").write_text("\n".join(f"Line {i}" for i in range(160)), encoding="utf-8")
    (office_dir / "ToDo.md").write_text("# ToDo\n## Việc đang mở\n- [x] Việc cũ lẫn vào mục mở\n", encoding="utf-8")
    (office_dir / "handoff.md").write_text("# Handoff\n", encoding="utf-8")
    (office_dir / "JD.md").write_text(
        "---\nid: DOC-BAD\nagent_id: T-02\nalias: '@Bad'\ntitle: 'Bad'\ndomain: '01'\nstatus: active\nversion: '5.0.0'\n---\n"
        "<identity>Bad</identity>\n<autonomy_scope>\ncan_decide: [a]\nmust_escalate: [b]\n</autonomy_scope>\n"
        "<tool_bag>cli</tool_bag>\n<interaction_contract>bàn giao</interaction_contract>\n"
        "<environment_and_paths>local</environment_and_paths>\n<wakeup_and_schedule>on-demand</wakeup_and_schedule>\n",
        encoding="utf-8",
    )

    rep = auditor.check_living_office_v5(office_dir, strict_v5=True)
    err_txt = "\n".join(rep["errors"])
    assert "Memory.md vượt ngưỡng 150 dòng" in err_txt
    assert "Reader-First" in err_txt


def test_auditor_verify_verdicts_enforces_evidence_and_deterministic_verdict(tmp_path: Path):
    import subprocess

    skill_dir = _make_demo_skill(tmp_path / "vv")
    auditor_script = SKILL_DIR / "subskills" / "skill-agent-auditor" / "scripts" / "audit_skill_or_agent.py"

    # Case 1: 4 aspects SHIP_READY, 0 P0/P1, P2 có trích dẫn thật (>= 12 ký tự) -> SHIP_READY & rc=0
    clean_verdicts = [
        {
            "aspect": "routing_and_contract",
            "verdict": "SHIP_READY",
            "summary": "OK",
            "p0": [],
            "p1": [],
            "p2": [
                {
                    "file_path": "SKILL.md",
                    "evidence_quote": "1. Khong bo qua test.",
                    "issue": "Note nho",
                    "fix_hint": "Optional",
                }
            ],
        },
        {"aspect": "5tier_allocation_and_graph", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "hard_invariants_and_safety", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    valid_t1 = {
        "target_skill": str(skill_dir),
        "tier1_verdict": "PASS",
        "skill_report": {"strict_v5": True, "cli_telemetry": {"total_scripts": 1}},
        "pytest_report": {"status": "passed"},
    }
    res_clean = auditor.aggregate_and_verify_aspect_verdicts(
        skill_dir, None, clean_verdicts, min_aspects=4, tier1_report=valid_t1
    )
    assert res_clean["final_verdict"] == "SHIP_READY"
    assert res_clean["unverified_count"] == 0
    assert res_clean["missing_files"] == []
    assert res_clean["unverified_quotes"] == []

    # Thiếu --tier1-report khi min_aspects >= 4 phải bị chặn TIER1_REPORT_MISSING
    res_no_t1 = auditor.aggregate_and_verify_aspect_verdicts(skill_dir, None, clean_verdicts, min_aspects=4)
    assert res_no_t1["final_verdict"] == "ITERATE_REQUIRED"
    assert "TIER1_REPORT_MISSING" in res_no_t1["tier1_gate_failures"]

    # Gói có script nhưng pytest_status == "missing" phải bị chặn
    t1_missing_pytest = {**valid_t1, "pytest_report": {"status": "missing"}}
    res_miss_pt = auditor.aggregate_and_verify_aspect_verdicts(
        skill_dir, None, clean_verdicts, min_aspects=4, tier1_report=t1_missing_pytest
    )
    assert res_miss_pt["final_verdict"] == "ITERATE_REQUIRED"
    assert any("TIER1_TESTS_NOT_PASSED_FOR_SCRIPT_SKILL" in g for g in res_miss_pt["tier1_gate_failures"])

    # target_skill không khớp skill_dir phải bị chặn TIER1_TARGET_MISMATCH
    t1_wrong_target = {**valid_t1, "target_skill": str(tmp_path / "other_skill")}
    res_wrong_t = auditor.aggregate_and_verify_aspect_verdicts(
        skill_dir, None, clean_verdicts, min_aspects=4, tier1_report=t1_wrong_target
    )
    assert res_wrong_t["final_verdict"] == "ITERATE_REQUIRED"
    assert any("TIER1_TARGET_MISMATCH" in g for g in res_wrong_t["tier1_gate_failures"])

    v_ok_file = tmp_path / "verdicts_ok.json"
    v_ok_file.write_text(json.dumps(clean_verdicts, ensure_ascii=False), encoding="utf-8")
    t1_ok_file = tmp_path / "tier1_ok.json"
    t1_ok_file.write_text(json.dumps(valid_t1, ensure_ascii=False), encoding="utf-8")
    proc_ok = subprocess.run(
        [
            sys.executable,
            str(auditor_script),
            "--path",
            str(skill_dir),
            "--verify-verdicts",
            str(v_ok_file),
            "--tier1-report",
            str(t1_ok_file),
            "--json",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_ok.returncode == 0

    # Case 2: Trùng lặp tên aspect (duplicate spoofing) -> phải bị chặn ITERATE_REQUIRED
    dup_verdicts = [clean_verdicts[0], clean_verdicts[0], clean_verdicts[0], clean_verdicts[0]]
    res_dup = auditor.aggregate_and_verify_aspect_verdicts(skill_dir, None, dup_verdicts, min_aspects=4)
    assert res_dup["final_verdict"] == "ITERATE_REQUIRED"
    assert res_dup["duplicate_aspects"] == ["routing_and_contract"]

    # Case 2b: Chỉ có 2 aspects -> mặc định min_aspects=4 chặn SHIP_READY
    res_few = auditor.aggregate_and_verify_aspect_verdicts(skill_dir, None, clean_verdicts[:2], min_aspects=4)
    assert res_few["final_verdict"] == "ITERATE_REQUIRED"

    # Case 3: Trích dẫn quá ngắn (< 12 ký tự) ở P2 -> QUOTE_TOO_SHORT & unverified_count > 0 chặn SHIP_READY
    short_quote_verdicts = [
        {
            "aspect": "routing_and_contract",
            "verdict": "SHIP_READY",
            "summary": "Short quote",
            "p0": [],
            "p1": [],
            "p2": [{"file_path": "SKILL.md", "evidence_quote": "Demo", "issue": "Too short", "fix_hint": "Quote longer"}],
        },
        {"aspect": "5tier_allocation_and_graph", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "hard_invariants_and_safety", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    res_short = auditor.aggregate_and_verify_aspect_verdicts(skill_dir, None, short_quote_verdicts, min_aspects=4)
    assert res_short["final_verdict"] == "ITERATE_REQUIRED"
    assert res_short["unverified_quotes"][0]["reason"] == "QUOTE_TOO_SHORT"

    # Case 4: Có 1 P1 nhưng subagent tự ghi SHIP_READY -> Python ép ITERATE_REQUIRED & rc=1
    cheating_verdicts = [
        {
            "aspect": "routing_and_contract",
            "verdict": "SHIP_READY",
            "summary": "Cheating verdict",
            "p0": [],
            "p1": [
                {
                    "file_path": "scripts/cli.py",
                    "evidence_quote": "p = argparse.ArgumentParser()",
                    "issue": "P1 test",
                    "fix_hint": "Fix it",
                }
            ],
            "p2": [],
        },
        {"aspect": "5tier_allocation_and_graph", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "hard_invariants_and_safety", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    res_cheat = auditor.aggregate_and_verify_aspect_verdicts(skill_dir, None, cheating_verdicts)
    assert res_cheat["final_verdict"] == "ITERATE_REQUIRED"
    assert res_cheat["total_p1"] == 1
    assert res_cheat["unverified_count"] == 0

    v_bad_file = tmp_path / "verdicts_bad.json"
    v_bad_file.write_text(json.dumps(cheating_verdicts, ensure_ascii=False), encoding="utf-8")
    proc_bad = subprocess.run(
        [sys.executable, str(auditor_script), "--path", str(skill_dir), "--verify-verdicts", str(v_bad_file), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_bad.returncode == 1

    # Case 5: Bịa file_path và bịa evidence_quote -> bắt đúng missing_files & unverified_quotes
    hallucinated_verdicts = [
        {
            "aspect": "hard_invariants_and_safety",
            "verdict": "ITERATE_REQUIRED",
            "summary": "Hallucinated",
            "p0": [
                {
                    "file_path": "scripts/fake_ghost.py",
                    "evidence_quote": "doan trich khong ton tai tren dia 12345",
                    "issue": "Fake file",
                    "fix_hint": "None",
                }
            ],
            "p1": [
                {
                    "file_path": "SKILL.md",
                    "evidence_quote": "chuoi bia dat hoan toan khong co trong SKILL",
                    "issue": "Fake quote",
                    "fix_hint": "None",
                }
            ],
            "p2": [],
        },
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    res_hal = auditor.aggregate_and_verify_aspect_verdicts(skill_dir, None, hallucinated_verdicts)
    assert res_hal["final_verdict"] == "ITERATE_REQUIRED"
    assert len(res_hal["missing_files"]) == 1
    assert len(res_hal["unverified_quotes"]) == 1
    assert len(res_hal["hallucination_warnings"]) == 2


def test_eval_trigger_and_runtime_telemetry_logging(tmp_path: Path):
    import subprocess

    skill_dir = _make_demo_skill(tmp_path / "eval_demo")
    eval_script = SKILL_DIR / "scripts" / "eval_trigger.py"

    # 1. Cấm silent fallback sang heuristic khi thiếu cờ --heuristic/--with-llm/--prompt-only
    proc_no_mode = subprocess.run(
        [sys.executable, str(eval_script), str(skill_dir)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_no_mode.returncode == 2

    # 2. Trần circuit breaker --trials > 5 bị chặn
    proc_trials = subprocess.run(
        [sys.executable, str(eval_script), str(skill_dir), "--heuristic", "--trials", "9"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_trials.returncode == 2

    # 3. --output có sẵn file bị chặn khi thiếu --force
    existing_out = tmp_path / "out.json"
    existing_out.write_text("{}", encoding="utf-8")
    proc_out = subprocess.run(
        [sys.executable, str(eval_script), str(skill_dir), "--heuristic", "--output", str(existing_out)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_out.returncode == 1

    # 4. --prompt-only --dry-run không ghi EVAL_PROMPT.md
    proc_po_dry = subprocess.run(
        [sys.executable, str(eval_script), str(skill_dir), "--prompt-only", "--dry-run"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_po_dry.returncode == 0
    assert not (skill_dir / "EVAL_PROMPT.md").exists()

    # 5. --with-llm --dry-run KHÔNG gọi agy ra ngoài (dù PATH rỗng)
    import os

    clean_env = dict(os.environ)
    clean_env["PATH"] = ""
    proc_llm_dry = subprocess.run(
        [sys.executable, str(eval_script), str(skill_dir), "--with-llm", "--dry-run", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=clean_env,
    )
    assert proc_llm_dry.returncode == 0
    dry_payload = json.loads(proc_llm_dry.stdout)
    assert dry_payload["status"] == "dry-run"
    assert dry_payload["estimated_llm_calls"] >= 1

    # 6. --heuristic không còn gắn nhãn "ĐẠT CHUẨN XUẤT BẢN!" và --json đánh dấu is_heuristic=True
    proc_heur_txt = subprocess.run(
        [sys.executable, str(eval_script), str(skill_dir), "--heuristic"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert "ĐẠT CHUẨN XUẤT BẢN" not in proc_heur_txt.stdout
    assert "HEURISTIC SMOKE-TEST ONLY" in proc_heur_txt.stdout

    proc_heur_json = subprocess.run(
        [sys.executable, str(eval_script), str(skill_dir), "--heuristic", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    heur_data = json.loads(proc_heur_json.stdout)
    assert heur_data["summary"]["is_heuristic"] is True
    assert heur_data["summary"]["synthetic_baseline"] is True

    # 7. Baseline không lặp tên skill trong cả 5 POS queries
    import eval_trigger as et  # noqa: E402

    base_cases = et.generate_baseline_test_cases("my-unique-skill", "Kỹ năng thử nghiệm. Dùng khi kiểm tra dữ liệu. Không dùng cho sản xuất.")
    pos_queries = [c["query"] for c in base_cases if c["expected_trigger"]]
    non_literal = [q for q in pos_queries if "my unique skill" not in q.lower()]
    assert len(non_literal) >= 3

    # 8. Kiểm tra append_runtime_telemetry ghi được error_detail (kể cả office_report errors qua CLI --log-telemetry)
    office_dir = tmp_path / "tel_office"
    (office_dir / "reports").mkdir(parents=True, exist_ok=True)
    (office_dir / "Memory.md").write_text("\n".join(f"L{i}" for i in range(160)), encoding="utf-8")
    (office_dir / "ToDo.md").write_text("# ToDo\n- [ ] Task\n", encoding="utf-8")
    (office_dir / "handoff.md").write_text("# Handoff\n", encoding="utf-8")
    (office_dir / "JD.md").write_text(
        "---\nid: DOC-TEL\nagent_id: T-03\nalias: '@Tel'\ntitle: 'Tel'\ndomain: '01'\nstatus: active\nversion: '5.0.0'\n---\n"
        "<identity>Tel</identity>\n<autonomy_scope>\ncan_decide: [a]\nmust_escalate: [b]\n</autonomy_scope>\n"
        "<tool_bag>cli</tool_bag>\n<interaction_contract>nghiệm thu bàn giao</interaction_contract>\n"
        "<environment_and_paths>local</environment_and_paths>\n<wakeup_and_schedule>on-demand</wakeup_and_schedule>\n",
        encoding="utf-8",
    )
    auditor_script = SKILL_DIR / "subskills" / "skill-agent-auditor" / "scripts" / "audit_skill_or_agent.py"
    proc_tel = subprocess.run(
        [
            sys.executable,
            str(auditor_script),
            "--path",
            str(skill_dir),
            "--office",
            str(office_dir),
            "--strict-v5",
            "--skip-tests",
            "--skip-cli-probe",
            "--log-telemetry",
            "--json",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_tel.returncode == 1
    tel_rec = json.loads((office_dir / "reports" / "cli_telemetry.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert "150 dòng" in tel_rec["error_detail"]


def test_reflection_fanout_workflow_file_exists_and_clean():
    wf = SKILL_DIR / "subskills" / "skill-reflection" / "workflows" / "reflection_fanout_workflow.py"
    assert wf.is_file()
    raw = wf.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    txt = raw.decode("utf-8")
    assert "parallel(" in txt
    assert "--reflection-only" in txt
    assert "--verify-verdicts" in txt
    assert "c:\\" not in txt.lower() and "file:///" not in txt.lower()


def test_audit_fanout_workflow_file_exists_and_clean():
    wf_file = SKILL_DIR / "subskills" / "skill-agent-auditor" / "workflows" / "audit_fanout_workflow.py"
    assert wf_file.is_file()
    raw = wf_file.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8")
    assert "parallel(" in text
    assert "audit_skill_or_agent.py" in text
    assert "--verify-verdicts" in text
    assert "4+2" in text and "4+1" not in text
    assert "c:\\" not in text.lower() and "file:///" not in text.lower()


def test_dynamic_workflow_template_and_orchestration_reference():
    tpl_file = SKILL_DIR / "templates" / "DYNAMIC_WORKFLOW_TEMPLATE.py"
    assert tpl_file.is_file()
    raw_tpl = tpl_file.read_bytes()
    assert not raw_tpl.startswith(b"\xef\xbb\xbf")
    tpl_txt = raw_tpl.decode("utf-8")
    assert 'shutil.which("python")' in tpl_txt
    assert "parallel(" in tpl_txt
    assert "draft = await agent(" in tpl_txt
    assert "critique = await agent(" in tpl_txt
    assert "json.dumps(draft" in tpl_txt
    assert "schema=OUTPUT_SCHEMA" in tpl_txt
    assert "c:\\" not in tpl_txt.lower() and "file:///" not in tpl_txt.lower()

    ref11 = SKILL_DIR / "references" / "11_deterministic_cli_invariants_and_runtime_telemetry.md"
    ref_txt = ref11.read_text(encoding="utf-8")
    assert "4+2" in ref_txt and "4+1" not in ref_txt
    assert "invoke_subagent" in ref_txt and "run_workflow" in ref_txt
    assert "run-workflow" in ref_txt and "agy-customizations" in ref_txt


def test_linter_tier2_exemption_anti_bypass_and_hygiene_gates(tmp_path: Path):
    # 1. Khía cạnh 2 thuần giao tiếp: miễn cảnh báo thiếu scripts/ và nhận diện đúng is_aspect2_speak_only
    t2_dir = tmp_path / "tier2-pure"
    (t2_dir / "references").mkdir(parents=True, exist_ok=True)
    (t2_dir / "templates").mkdir(parents=True, exist_ok=True)
    (t2_dir / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
    (t2_dir / "templates" / "tpl.md").write_text("# Template\n", encoding="utf-8")
    (t2_dir / "SKILL.md").write_text(
        "---\n"
        "name: tier2-pure\n"
        "version: 5.0.0\n"
        "description: \"Kỹ năng tư vấn thuần văn bản. Dùng khi soạn nội dung. Không dùng cho chạy mã.\"\n"
        "metadata:\n"
        "  cc.aspects: \"3\"\n"
        "---\n\n"
        "# Tier 2 Pure\n\n"
        "<identity>\nPure speak-only\n</identity>\n\n"
        "<trigger_routing>\nXem [guide.md](references/guide.md)\n</trigger_routing>\n\n"
        "## Gotchas\n1. Khong dung regex cham van phong.\n",
        encoding="utf-8",
    )
    l_t2 = lsp.SkillLinter(str(t2_dir), strict_v5=True)
    assert l_t2.lint_all(quiet=True)
    assert l_t2.is_aspect2_speak_only is True
    assert l_t2.is_tier2_speak_only is True
    assert l_t2.build_aspects_declared == [3]
    assert 3 in l_t2.build_aspects_detected
    assert l_t2.detected_tier == 3
    assert any("Gói Cấp 3 thuần giao tiếp đạt chuẩn" in p for p in l_t2.passes)
    assert not any("Lớp 4 (scripts/)" in w for w in l_t2.warnings)

    # 2. Anti-Bypass Guard: gắn cc.aspects "2" nhưng gọi call_mcp_tool -> cảnh báo [Undeclared Aspect 4]
    fake_t2 = tmp_path / "fake-tier2"
    (fake_t2 / "references").mkdir(parents=True, exist_ok=True)
    (fake_t2 / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
    (fake_t2 / "SKILL.md").write_text(
        "---\n"
        "name: fake-tier2\n"
        "version: 5.0.0\n"
        "description: \"Kỹ năng giả Khía cạnh 2. Dùng khi gọi công cụ. Không dùng hỏi chung.\"\n"
        "metadata:\n"
        "  cc.aspects: \"3\"\n"
        "allowed-tools: t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11\n"
        "---\n\n"
        "# Fake Tier 2\n\n"
        "<identity>\nFake\n</identity>\n\n"
        "<trigger_routing>\nGọi `call_mcp_tool` tại [guide.md](references/guide.md)\n</trigger_routing>\n\n"
        "## Gotchas\n1. Khong bo qua khoa.\n",
        encoding="utf-8",
    )
    (fake_t2 / "references" / "unused_orphan.md").write_text("# Orphan\n", encoding="utf-8")
    (fake_t2 / "AGENTS.md").write_bytes(b"x" * 8300)

    l_fake = lsp.SkillLinter(str(fake_t2), strict_v5=True)
    assert not l_fake.lint_all(quiet=True)
    assert l_fake.is_aspect2_speak_only is False
    assert l_fake.is_tier2_speak_only is False
    assert any("[Undeclared Aspect 4]" in e for e in l_fake.errors)
    assert any("[Orphan Reference]" in w and "unused_orphan.md" in w for w in l_fake.warnings)
    assert any("[Tool Overload]" in w for w in l_fake.warnings)
    assert any("[Rule Budget]" in e for e in l_fake.errors)
    assert lsp.SkillLinter.check_seven_tier_hygiene is lsp.SkillLinter.check_six_aspects_hygiene

    l_fake_soft = lsp.SkillLinter(str(fake_t2), strict_v5=False)
    l_fake_soft.lint_all(quiet=True)
    assert any("[Undeclared Aspect 4]" in w for w in l_fake_soft.warnings)

    # 3. AST --json / --dry-run không dính comment/docstring
    ast_skill = _make_demo_skill(
        tmp_path / "ast_flags",
        script_body='"""Ho tro --json va --dry-run chi o docstring."""\n# --dry-run --json\nprint("hello")\n',
    )
    l_ast = lsp.SkillLinter(str(ast_skill), strict_v5=True)
    assert l_ast.lint_all(quiet=True)
    assert l_ast.cli_telemetry["json_flag_count"] == 0
    assert l_ast.cli_telemetry["dry_run_flag_count"] == 0


def test_auditor_fast_mode_and_verify_verdicts_tier1_gate(tmp_path: Path):
    import subprocess
    import time

    skill_dir = _make_demo_skill(tmp_path / "fast_vv")
    auditor_script = SKILL_DIR / "subskills" / "skill-agent-auditor" / "scripts" / "audit_skill_or_agent.py"

    # 1. --fast hoàn tất < 3s và skip pytest
    t0 = time.perf_counter()
    proc_fast = subprocess.run(
        [sys.executable, str(auditor_script), "--path", str(skill_dir), "--strict-v5", "--fast", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    elapsed = time.perf_counter() - t0
    assert proc_fast.returncode == 0
    assert elapsed < 3.0, f"--fast took too long: {elapsed:.2f}s"
    fast_rep = json.loads(proc_fast.stdout)
    assert fast_rep["pytest_report"]["status"] == "skipped"

    # 2. --verify-verdicts --tier1-report chặn SHIP_READY khi pytest bị skip ở gói có scripts/
    clean_verdicts = [
        {"aspect": "routing_and_contract", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "5tier_allocation_and_graph", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "hard_invariants_and_safety", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    res_skip = auditor.aggregate_and_verify_aspect_verdicts(
        skill_dir, None, clean_verdicts, min_aspects=4, tier1_report=fast_rep
    )
    assert res_skip["final_verdict"] == "ITERATE_REQUIRED"
    assert any("TIER1_TESTS_NOT_PASSED_FOR_SCRIPT_SKILL" in g for g in res_skip["tier1_gate_failures"])

    # 3. --tier1-report có tier1_verdict FAIL cũng bị khóa
    bad_t1 = {**fast_rep, "tier1_verdict": "FAIL", "pytest_report": {"status": "passed"}}
    res_t1_fail = auditor.aggregate_and_verify_aspect_verdicts(
        skill_dir, None, clean_verdicts, min_aspects=4, tier1_report=bad_t1
    )
    assert res_t1_fail["final_verdict"] == "ITERATE_REQUIRED"
    assert any("TIER1_VERDICT_NOT_PASS" in g for g in res_t1_fail["tier1_gate_failures"])

    # 4. Chặn tên aspect lạ & chặn path escape ra ngoài skill_dir
    escaped_file = tmp_path / "secret_outside.txt"
    escaped_file.write_text("TOP SECRET OUTSIDE CONTENT\n", encoding="utf-8")
    bad_scope = [
        {
            "aspect": "invented_aspect_xyz",
            "verdict": "SHIP_READY",
            "summary": "Bad aspect",
            "p0": [],
            "p1": [
                {
                    "file_path": "../../secret_outside.txt",
                    "evidence_quote": "TOP SECRET OUTSIDE CONTENT",
                    "issue": "Out of scope",
                    "fix_hint": "Block",
                }
            ],
            "p2": [],
        },
        {"aspect": "5tier_allocation_and_graph", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "hard_invariants_and_safety", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    res_scope = auditor.aggregate_and_verify_aspect_verdicts(skill_dir, None, bad_scope, min_aspects=4)
    assert res_scope["final_verdict"] == "ITERATE_REQUIRED"
    assert "invented_aspect_xyz" in res_scope["invalid_aspects"]
    assert len(res_scope["missing_files"]) == 1


def test_init_skill_workflow_and_evals_scaffold(tmp_path: Path):
    # 1. --type workflow tạo workflows/README.md + evals/README.md + cc.aspects "3,4,5", không tạo office
    wf_dir = init_sk.init_skill("daily-sync-wf", domain="ops", parent_path=str(tmp_path), skill_type="workflow", as_json=True)
    assert (wf_dir / "workflows" / "README.md").is_file()
    assert "Cấp 5" in (wf_dir / "workflows" / "README.md").read_text(encoding="utf-8")
    assert (wf_dir / "evals" / "README.md").is_file()
    assert not (tmp_path / "daily-sync-wf_office").exists()
    wf_skill_txt = (wf_dir / "SKILL.md").read_text(encoding="utf-8")
    assert 'cc.aspects: "3,4,5"' in wf_skill_txt
    assert "cc.maturity_tier" not in wf_skill_txt
    l_wf = lsp.SkillLinter(str(wf_dir), strict_v5=True)
    assert l_wf.lint_all(quiet=True), f"Workflow scaffold errors: {l_wf.errors}"
    assert l_wf.build_aspects_declared == [3, 4, 5]
    assert 5 in l_wf.build_aspects_detected
    assert l_wf.detected_tier == 5

    # 2. --type agent tạo đủ thành phần Khía cạnh 5 trong JD.md và cc.aspects "2,3,4,6"
    ag_parent = tmp_path / "ag_ws" / ".agents" / "skills"
    ag_parent.mkdir(parents=True, exist_ok=True)
    ag_office = tmp_path / "ag_ws" / "workspace_ops" / "offices" / "Agent_Tier5"
    ag_dir = init_sk.init_skill("tier5-ops", domain="ops", parent_path=str(ag_parent), skill_type="agent", office_path=str(ag_office), as_json=True)
    assert 'cc.aspects: "2,3,4,6"' in (ag_dir / "SKILL.md").read_text(encoding="utf-8")
    jd_txt = (ag_office / "JD.md").read_text(encoding="utf-8")
    assert "(Cấp 6)" in jd_txt
    for kw in ("Tầm nhìn", "can_decide:", "xoay xở theo tình huống", "số lần thử tối đa", "Kiểm chứng kết quả độc lập", "Cơ chế rút kinh nghiệm"):
        assert kw in jd_txt


def test_linter_workflows_precommit_hygiene_and_cli_branches(tmp_path: Path):
    import ast
    import subprocess

    # Kiểm tra compile top-level await cho 2 workflows thật của /skill
    for wf_p in (
        SKILL_DIR / "subskills" / "skill-agent-auditor" / "workflows" / "audit_fanout_workflow.py",
        SKILL_DIR / "subskills" / "skill-reflection" / "workflows" / "reflection_fanout_workflow.py",
    ):
        compile(wf_p.read_text(encoding="utf-8"), str(wf_p), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)

    wf_skill = _make_demo_skill(tmp_path / "wf_check")
    (wf_skill / "workflows").mkdir(parents=True, exist_ok=True)
    (wf_skill / "workflows" / "run_demo.py").write_text(
        "import sys\nasync def _x():\n    return sys.executable\nres = await _x()\n",
        encoding="utf-8",
    )
    (wf_skill / "STRAY_DOC.md").write_text("# Stray\n", encoding="utf-8")
    (wf_skill / "AGENTS.md").write_bytes(b"z" * 8300)

    linter = lsp.SkillLinter(str(wf_skill), strict_v5=True)
    assert not linter.lint_all(quiet=True)
    assert any("[Workflow Runtime]" in w for w in linter.warnings)
    assert any("[Orphan Root Doc]" in w and "STRAY_DOC.md" in w for w in linter.warnings)

    gate_res = pcgate.validate_files([wf_skill / "SKILL.md"], strict_v5=True)
    assert not gate_res["passed"]
    assert any("Rule Budget" in e for e in gate_res["errors"])

    lint_script = SKILL_DIR / "scripts" / "lint_skill_package.py"
    p_no_path = subprocess.run([sys.executable, str(lint_script), "--strict-v5", "--json"], capture_output=True, text=True, encoding="utf-8")
    assert p_no_path.returncode == 1 and "error_hint" in json.loads(p_no_path.stdout)
    p_ag = subprocess.run([sys.executable, str(lint_script), "--check-agents-md", str(wf_skill / "AGENTS.md"), "--json"], capture_output=True, text=True, encoding="utf-8")
    assert p_ag.returncode == 1
    p_all = subprocess.run([sys.executable, str(lint_script), "--all-skills", str(wf_skill.parent), "--strict-v5", "--json"], capture_output=True, text=True, encoding="utf-8")
    assert p_all.returncode == 1 and "error_hint" in json.loads(p_all.stdout)


def _make_agent_with_office(
    root: Path,
    name: str,
    meta_block: str,
    wakeup_text: str = "Chạy theo lệnh (`On-demand`).",
    extra_body: str = "",
    gotchas_body: str = "1. Không chạy Cron hay daemon bừa bãi.\n",
    with_script: bool = True,
) -> Path:
    ws = root / "ws"
    skill_dir = ws / ".agents" / "skills" / name
    office_dir = ws / "workspace_ops" / "offices" / f"Agent_{name}"
    (skill_dir / "references").mkdir(parents=True, exist_ok=True)
    (skill_dir / "templates").mkdir(parents=True, exist_ok=True)
    (skill_dir / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
    (skill_dir / "templates" / "out.md").write_text("# Out\n", encoding="utf-8")
    if with_script:
        (skill_dir / "scripts" / "tests").mkdir(parents=True, exist_ok=True)
        (skill_dir / "scripts" / "cli.py").write_text(
            "import argparse\np = argparse.ArgumentParser()\np.add_argument('--json', action='store_true')\nif __name__ == '__main__':\n    p.parse_args()\n",
            encoding="utf-8",
        )
        (skill_dir / "scripts" / "tests" / "test_cli.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")

    (office_dir / "reports").mkdir(parents=True, exist_ok=True)
    (office_dir / "Memory.md").write_text("# Memory\n1. OK\n", encoding="utf-8")
    (office_dir / "ToDo.md").write_text("# ToDo\n- [ ] Task\n", encoding="utf-8")
    (office_dir / "handoff.md").write_text("# Handoff\n", encoding="utf-8")
    (office_dir / "JD.md").write_text(
        f"---\nid: DOC-{name}\nagent_id: A-99\nalias: '@{name}'\ntitle: '{name}'\ndomain: '01'\nstatus: active\nversion: '5.0.0'\n---\n"
        "<identity>Agent</identity>\n<autonomy_scope>\ncan_decide: [a]\nmust_escalate: [b]\n</autonomy_scope>\n"
        "<tool_bag>cli</tool_bag>\n<interaction_contract>bàn giao</interaction_contract>\n"
        "<environment_and_paths>local</environment_and_paths>\n"
        f"<wakeup_and_schedule>\n{wakeup_text}\n</wakeup_and_schedule>\n",
        encoding="utf-8",
    )
    rel_off = f"../../../workspace_ops/offices/Agent_{name}"
    (skill_dir / "SKILL.md").write_text(
        f"---\nname: {name}\nversion: 5.0.0\n"
        f'description: "Agent {name} kiểm định mô hình 6 khía cạnh. Dùng khi kiểm thử. Không dùng cho việc khác."\n'
        f"metadata:\n{meta_block}\n---\n\n"
        f"# `{name}`\n\n<identity>\nAgent {name}\n</identity>\n\n"
        "<office_gateway>\n"
        f"- [`JD.md`]({rel_off}/JD.md) · [`handoff.md`]({rel_off}/handoff.md) · [`Memory.md`]({rel_off}/Memory.md) · [`ToDo.md`]({rel_off}/ToDo.md) · [`reports/`]({rel_off}/reports/)\n"
        "</office_gateway>\n\n"
        f"<trigger_routing>\nXem [guide.md](references/guide.md), [out.md](templates/out.md){', và [cli.py](scripts/cli.py)' if with_script else ''}\n{extra_body}\n</trigger_routing>\n\n"
        f"## Gotchas\n{gotchas_body}",
        encoding="utf-8",
    )
    (skill_dir / "CHANGELOG.md").write_text(
        f"# Changelog\n\n## [5.0.0] - 2026-12-18\n### Added\n- Initial release of `{name}`.\n",
        encoding="utf-8",
    )
    return skill_dir


def test_six_aspects_nonlinear_agent_and_legacy_fallback(tmp_path: Path):
    # 1. Agent phi tuyến tính "2,3,4,6" (không có Khía cạnh 4 dù Gotchas nhắc Cron/webhook/daemon)
    ag_nl = _make_agent_with_office(
        tmp_path / "nl",
        "agent-nl",
        '  cc.aspects: "2,3,4,6"',
        wakeup_text="Chạy theo lệnh (`On-demand`).",
        gotchas_body="1. Không chạy Cron, webhook hay daemon nền khi chưa cần.\n",
    )
    l_nl = lsp.SkillLinter(str(ag_nl), strict_v5=True)
    assert l_nl.lint_all(quiet=True), f"Unexpected errors: {l_nl.errors}"
    assert l_nl.warnings == [], f"Unexpected warnings: {l_nl.warnings}"
    assert l_nl.is_virtual_employee is True
    assert l_nl.build_aspects_declared == [2, 3, 4, 6]
    assert l_nl.build_aspects_detected == [2, 3, 4, 6]
    assert 5 not in l_nl.build_aspects_detected
    assert l_nl.coordination_mode is None

    # 2. Agent "2,3,4,6,7B" có invoke_subagent trong thân SKILL.md -> coordination_mode="7B", 6 in detected
    ag_6b = _make_agent_with_office(
        tmp_path / "ag6b",
        "agent-6b",
        '  cc.aspects: "2,3,4,6,7B"',
        extra_body="Điều phối qua `invoke_subagent`.",
    )
    l_6b = lsp.SkillLinter(str(ag_6b), strict_v5=True)
    assert l_6b.lint_all(quiet=True)
    assert l_6b.coordination_mode == "7B"
    assert l_6b.build_aspects_declared == [2, 3, 4, 6, 7]
    assert l_6b.build_aspects_detected == [2, 3, 4, 6, 7]
    assert 5 not in l_6b.build_aspects_detected

    # 3. Legacy fallback: cc.maturity_tier -> map sang aspects + [Deprecated Metadata] WARNING (APPROVED cả khi --strict-v5)
    ag_leg = _make_agent_with_office(tmp_path / "leg", "agent-leg", "  cc.maturity_tier: 5")
    l_leg = lsp.SkillLinter(str(ag_leg), strict_v5=True)
    assert l_leg.lint_all(quiet=True)
    assert l_leg.build_aspects_declared == [2, 3, 4, 6]
    assert any("[Deprecated Metadata]" in w for w in l_leg.warnings)
    assert not any("[Deprecated Metadata]" in e for e in l_leg.errors)

    # 4. Non-string YAML lists ([2, 3, 4, 6] & multi-line) -> warning ở strict_v5=False, ERROR ở strict_v5=True
    ag_arr = _make_agent_with_office(tmp_path / "arr", "agent-arr", "  cc.aspects: [2, 3, 4, 6]")
    l_arr_soft = lsp.SkillLinter(str(ag_arr), strict_v5=False)
    assert l_arr_soft.lint_all(quiet=True)
    assert l_arr_soft.build_aspects_declared == [2, 3, 4, 6]
    assert any("[AAIF Metadata]" in w for w in l_arr_soft.warnings)

    l_arr = lsp.SkillLinter(str(ag_arr), strict_v5=True)
    assert not l_arr.lint_all(quiet=True)
    assert l_arr.build_aspects_declared == [2, 3, 4, 6]
    assert any("[AAIF Metadata]" in e for e in l_arr.errors)

    ag_ml = _make_agent_with_office(
        tmp_path / "ml",
        "agent-ml",
        "  cc.aspects:\n    - 2\n    - 3\n    - 4\n    - 6",
    )
    l_ml_soft = lsp.SkillLinter(str(ag_ml), strict_v5=False)
    assert l_ml_soft.lint_all(quiet=True)
    assert any("[AAIF Metadata]" in w for w in l_ml_soft.warnings)

    l_ml = lsp.SkillLinter(str(ag_ml), strict_v5=True)
    assert not l_ml.lint_all(quiet=True)
    assert l_ml.build_aspects_declared == [2, 3, 4, 6]
    assert any("[AAIF Metadata]" in e for e in l_ml.errors)

    # 5. Khử vòng lặp tự chứng thực Aspect 5: khai báo cc.aspects "2,3,4,6" nhưng thiếu JD.md/<office_gateway> -> không thể tự cấp Aspect 5
    bare_ag = tmp_path / "bare_ag"
    (bare_ag / "references").mkdir(parents=True, exist_ok=True)
    (bare_ag / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (bare_ag / "SKILL.md").write_text(
        "---\nname: bare-ag\nversion: 5.0.0\n"
        'description: "Agent tối thiểu. Dùng khi thử nghiệm. Không dùng thật."\n'
        'metadata:\n  cc.aspects: "2,3,4,6"\n---\n'
        "<identity>Bare</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_bare = lsp.SkillLinter(str(bare_ag), strict_v5=True)
    assert not l_bare.lint_all(quiet=True)
    assert l_bare.is_virtual_employee is False
    assert 6 not in l_bare.build_aspects_detected
    assert any("[Fake Aspect 6]" in e for e in l_bare.errors)
    assert any("[Fake Aspect 4]" in e for e in l_bare.errors)


def test_six_aspects_four_mismatch_guards_and_prose_cron_nontrigger(tmp_path: Path):
    # Guard 1: [Undeclared Aspect 4] khi thiếu 3 nhưng có CONNECTORS.md
    g1_dir = tmp_path / "g1_conn"
    (g1_dir / "references").mkdir(parents=True, exist_ok=True)
    (g1_dir / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (g1_dir / "CONNECTORS.md").write_text("# Connectors\n", encoding="utf-8")
    (g1_dir / "SKILL.md").write_text(
        "---\nname: g1-conn\nversion: 5.0.0\n"
        'description: "Test g1. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3"\n---\n'
        "<identity>G1</identity>\n<trigger_routing>[g.md](references/g.md) và [CONNECTORS.md](CONNECTORS.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_g1 = lsp.SkillLinter(str(g1_dir), strict_v5=True)
    assert not l_g1.lint_all(quiet=True)
    assert l_g1.is_aspect2_speak_only is False
    assert any("[Undeclared Aspect 4]" in e for e in l_g1.errors)

    l_g1_soft = lsp.SkillLinter(str(g1_dir), strict_v5=False)
    assert l_g1_soft.lint_all(quiet=True)
    assert any("[Undeclared Aspect 4]" in w for w in l_g1_soft.warnings)

    # Guard 2: [Fake Aspect 4] + chữ Cron/webhook/daemon trong văn bản xuôi & bảng KHÔNG kích hoạt Khía cạnh 4
    g2_dir = tmp_path / "g2_fake4"
    (g2_dir / "references").mkdir(parents=True, exist_ok=True)
    (g2_dir / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (g2_dir / "SKILL.md").write_text(
        "---\nname: g2-fake4\nversion: 5.0.0\n"
        'description: "Test g2. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3,5"\n---\n'
        "<identity>G2</identity>\n"
        "<trigger_routing>\n| Nhánh | Mô tả |\n| :--- | :--- |\n| Cron | Giải thích Cron, webhook, daemon bằng lời tại [g.md](references/g.md) |\n</trigger_routing>\n"
        "## Gotchas\n1. Không dùng Cron hay daemon tùy tiện.\n",
        encoding="utf-8",
    )
    l_g2 = lsp.SkillLinter(str(g2_dir), strict_v5=True)
    assert not l_g2.lint_all(quiet=True)
    assert 5 not in l_g2.build_aspects_detected
    assert any("[Fake Aspect 5]" in e for e in l_g2.errors)

    # Đối chứng cấu trúc Khía cạnh 4: JD.md <wakeup_and_schedule> có lịch cron 07:00 -> phát hiện Khía cạnh 4
    ag_sched = _make_agent_with_office(
        tmp_path / "sched",
        "agent-sched",
        '  cc.aspects: "2,3,4,5,6"',
        wakeup_text="Chạy định kỳ theo cron 07:00 hàng ngày.",
    )
    l_sched = lsp.SkillLinter(str(ag_sched), strict_v5=True)
    assert l_sched.lint_all(quiet=True)
    assert 5 in l_sched.build_aspects_detected
    assert not any("[Fake Aspect 5]" in w for w in l_sched.warnings)

    # Guard 3: [Conflicting Aspect 5] khi cc.aspects có 5 nhưng cc.type="workflow" (và trên subskill)
    g3_dir = tmp_path / "g3_conflict5"
    (g3_dir / "references").mkdir(parents=True, exist_ok=True)
    (g3_dir / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (g3_dir / "SKILL.md").write_text(
        "---\nname: g3-conflict5\nversion: 5.0.0\n"
        'description: "Test g3. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.type: "workflow"\n  cc.aspects: "3,5,6"\n---\n'
        "<identity>G3</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_g3 = lsp.SkillLinter(str(g3_dir), strict_v5=True)
    assert not l_g3.lint_all(quiet=True)
    assert l_g3.is_virtual_employee is False
    assert any("[Conflicting Aspect 6]" in e for e in l_g3.errors)

    sub_g3 = tmp_path / "parent_sub" / "subskills" / "sub-conflict5"
    (sub_g3 / "references").mkdir(parents=True, exist_ok=True)
    (sub_g3 / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (sub_g3 / "SKILL.md").write_text(
        "---\nname: sub-conflict5\nversion: 5.0.0\nuser-invocable: false\n"
        'description: "Subskill test. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3,6"\n---\n'
        "<identity>Sub</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_sub_g3 = lsp.SkillLinter(str(sub_g3), strict_v5=True)
    assert not l_sub_g3.lint_all(quiet=True)
    assert l_sub_g3.is_virtual_employee is False
    assert any("[Conflicting Aspect 6]" in e for e in l_sub_g3.errors)

    # Đối chứng workflows/*.py cố định (không có parallel(/agent() -> Aspect 4) vs fanout (có parallel(/agent() -> Aspect 6)
    wf_fixed = tmp_path / "wf_fixed"
    (wf_fixed / "references").mkdir(parents=True, exist_ok=True)
    (wf_fixed / "workflows").mkdir(parents=True, exist_ok=True)
    (wf_fixed / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (wf_fixed / "workflows" / "pipe.py").write_text("print('fixed step')\n", encoding="utf-8")
    (wf_fixed / "SKILL.md").write_text(
        "---\nname: wf-fixed\nversion: 5.0.0\n"
        'description: "Workflow cố định. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3,5"\n---\n'
        "<identity>WF</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_wf_fixed = lsp.SkillLinter(str(wf_fixed), strict_v5=True)
    l_wf_fixed.lint_all(quiet=True)
    assert 5 in l_wf_fixed.build_aspects_detected
    assert 6 not in l_wf_fixed.build_aspects_detected

    wf_fan = tmp_path / "wf_fan"
    (wf_fan / "references").mkdir(parents=True, exist_ok=True)
    (wf_fan / "workflows").mkdir(parents=True, exist_ok=True)
    (wf_fan / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (wf_fan / "workflows" / "fanout.py").write_text("res = await parallel(items, lambda x: agent(prompt=x))\n", encoding="utf-8")
    (wf_fan / "SKILL.md").write_text(
        "---\nname: wf-fan\nversion: 5.0.0\n"
        'description: "Workflow đa tác nhân. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3,7A"\n---\n'
        "<identity>WFF</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_wf_fan = lsp.SkillLinter(str(wf_fan), strict_v5=True)
    l_wf_fan.lint_all(quiet=True)
    assert l_wf_fan.coordination_mode == "7A"
    assert 7 in l_wf_fan.build_aspects_detected
    assert 5 not in l_wf_fan.build_aspects_detected

    # Guard 4: [Fake Aspect 7] & subskills/ KHÔNG được đếm thành Khía cạnh 6
    g4_dir = _make_agent_with_office(tmp_path / "g4_fake6", "agent-fake6", '  cc.aspects: "2,3,4,6,7"')
    (g4_dir / "subskills" / "helper").mkdir(parents=True, exist_ok=True)
    (g4_dir / "subskills" / "helper" / "SKILL.md").write_text("---\nname: helper\nuser-invocable: false\n---\n# Helper\n", encoding="utf-8")
    l_g4 = lsp.SkillLinter(str(g4_dir), strict_v5=True)
    assert not l_g4.lint_all(quiet=True)
    assert 7 not in l_g4.build_aspects_detected
    assert any("[Fake Aspect 7]" in e for e in l_g4.errors)

    # Kiểm tra to_dict() và tier1_brief trong audit_skill_or_agent.py
    rep_dict = l_sched.to_dict()
    for key in ("build_aspects_declared", "build_aspects_detected", "coordination_mode", "is_aspect2_speak_only", "detected_tier", "is_tier2_speak_only"):
        assert key in rep_dict
    audit_res = auditor.run_audit(
        ag_sched,
        None,
        strict_v5=True,
        emit_blind_prompts=True,
        run_tests=False,
        probe_cli=False,
    )
    judge1_prompt = audit_res["blind_judge_prompts"][0]["prompt"]
    assert "build_aspects_detected" in judge1_prompt
    assert "cc.aspects" in judge1_prompt
    assert "detected_tier" not in judge1_prompt


def test_init_skill_aspects_cli_valid_and_fail_fast(tmp_path: Path):
    import subprocess

    init_script = SKILL_DIR / "scripts" / "init_skill.py"
    ag_parent = tmp_path / "ws" / ".agents" / "skills"
    ag_parent.mkdir(parents=True, exist_ok=True)
    ag_office = tmp_path / "ws" / "workspace_ops" / "offices" / "Agent_Custom"

    # 1. Valid --type agent --aspects "2,3,4,6,7B" -> PASS và đạt linter --strict-v5
    proc_ok = subprocess.run(
        [
            sys.executable,
            str(init_script),
            "custom-agent",
            "--type",
            "agent",
            "--aspects",
            "2,3,4,6,7B",
            "--domain",
            "ops",
            "--path",
            str(ag_parent),
            "--office",
            str(ag_office),
            "--json",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_ok.returncode == 0, proc_ok.stderr
    skill_md_txt = (ag_parent / "custom-agent" / "SKILL.md").read_text(encoding="utf-8")
    assert 'cc.aspects: "2,3,4,6,7B"' in skill_md_txt
    assert "cc.maturity_tier" not in skill_md_txt

    # 2. Fail-fast trước khi ghi đĩa: agent thiếu 5, workflow thiếu 4, workflow chứa 5, token lạ 99
    for bad_name, bad_type, bad_aspects in (
        ("bad-ag", "agent", "2,3,4"),
        ("bad-wf", "workflow", "3,4"),
        ("bad-wf6", "workflow", "3,5,6"),
        ("bad-tok", "skill", "2,3,99"),
    ):
        proc_bad = subprocess.run(
            [
                sys.executable,
                str(init_script),
                bad_name,
                "--type",
                bad_type,
                "--aspects",
                bad_aspects,
                "--path",
                str(tmp_path),
                "--json",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert proc_bad.returncode == 1
        assert not (tmp_path / bad_name).exists()
        assert json.loads(proc_bad.stdout)["status"] == "error"

    created_payload = json.loads(proc_ok.stdout)
    assert created_payload["status"] == "created"
    assert created_payload["cc_aspects"] == "2,3,4,6,7B"


def test_hardening_linter_subskills_and_circuit_breaker(tmp_path: Path):
    import subprocess

    # 1. _detect_external_tool_signals bỏ qua Gotchas và không coi invoke_subagent/run_workflow là agent_tool_call (Aspect 3)
    gotcha_only = tmp_path / "gotcha_only"
    (gotcha_only / "references").mkdir(parents=True, exist_ok=True)
    (gotcha_only / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (gotcha_only / "SKILL.md").write_text(
        "---\nname: gotcha-only\nversion: 5.0.0\n"
        'description: "Kỹ năng nói thuần. Dùng khi tư vấn. Không dùng cho công cụ."\n'
        'metadata:\n  cc.aspects: "3,7A"\n---\n'
        "<identity>Pure</identity>\n"
        "<trigger_routing>Xem [g.md](references/g.md) hoặc gọi `invoke_subagent`.</trigger_routing>\n"
        "## Gotchas\n1. Cấm tự gọi `call_mcp_tool`, `run_command`, `webhook` hay:\n```bash\necho bad\n```\n",
        encoding="utf-8",
    )
    l_gotcha = lsp.SkillLinter(str(gotcha_only), strict_v5=True)
    assert l_gotcha.lint_all(quiet=True), l_gotcha.errors
    assert l_gotcha.tool_signals == []
    assert 5 not in l_gotcha.build_aspects_detected
    assert 7 in l_gotcha.build_aspects_detected

    # 2. workflows/tests/test_*.py bị loại khỏi wf_py_files; workflow có invoke_subagent không set has_fixed_workflow_py
    wf_mix = tmp_path / "wf_mix"
    (wf_mix / "references").mkdir(parents=True, exist_ok=True)
    (wf_mix / "workflows" / "tests").mkdir(parents=True, exist_ok=True)
    (wf_mix / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (wf_mix / "workflows" / "tests" / "test_pipe.py").write_text("def test_noop():\n    assert True\n", encoding="utf-8")
    (wf_mix / "workflows" / "test_ignore.py").write_text("x = 1\n", encoding="utf-8")
    (wf_mix / "workflows" / "orch.py").write_text("def run():\n    return invoke_subagent('x')\n", encoding="utf-8")
    (wf_mix / "SKILL.md").write_text(
        "---\nname: wf-mix\nversion: 5.0.0\n"
        'description: "Điều phối đa tác nhân. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3,7A"\n---\n'
        "<identity>WFMix</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_mix = lsp.SkillLinter(str(wf_mix), strict_v5=True)
    assert l_mix.lint_all(quiet=True), l_mix.errors
    assert 7 in l_mix.build_aspects_detected
    assert 5 not in l_mix.build_aspects_detected

    # 3. _parse_cc_metadata xử lý comment trong multiline list và _parse_aspects_spec không rò coord_mode khi lỗi
    fm_with_comments = (
        "metadata:\n"
        "  cc.note: # comment only\n"
        "  cc.aspects:\n"
        "    # comment line inside list\n"
        "    - 1 # root\n"
        "    - 2\n"
    )
    parsed_meta = lsp._parse_cc_metadata(fm_with_comments)
    assert parsed_meta["cc.note"] == ""
    assert parsed_meta["cc.aspects"] == "1,2"
    asp_set, asp_coord, asp_errs = lsp._parse_aspects_spec("2,7A,99")
    assert asp_set is None and asp_coord is None and asp_errs

    # 4. Soft orphan check cho examples/*.md và templates/*
    ex_tpl = tmp_path / "ex_tpl"
    (ex_tpl / "references").mkdir(parents=True, exist_ok=True)
    (ex_tpl / "examples").mkdir(parents=True, exist_ok=True)
    (ex_tpl / "templates").mkdir(parents=True, exist_ok=True)
    (ex_tpl / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (ex_tpl / "examples" / "unlinked_ex.md").write_text("# Ex\n", encoding="utf-8")
    (ex_tpl / "templates" / "unlinked_tpl.md").write_text("# Tpl\n", encoding="utf-8")
    (ex_tpl / "SKILL.md").write_text(
        "---\nname: ex-tpl\nversion: 5.0.0\n"
        'description: "Test orphan. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3"\n---\n'
        "<identity>Ex</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_orp = lsp.SkillLinter(str(ex_tpl), strict_v5=True)
    assert l_orp.lint_all(quiet=True)
    assert any("[Orphan Example]" in w and "unlinked_ex.md" in w for w in l_orp.warnings)
    assert any("[Orphan Template]" in w and "unlinked_tpl.md" in w for w in l_orp.warnings)
    # Khi references/*.md liên kết tới chúng -> hết cảnh báo mồ côi
    (ex_tpl / "references" / "g.md").write_text("# G\nXem unlinked_ex.md và unlinked_tpl.md\n", encoding="utf-8")
    l_linked = lsp.SkillLinter(str(ex_tpl), strict_v5=True)
    assert l_linked.lint_all(quiet=True)
    assert not any("[Orphan Example]" in w or "[Orphan Template]" in w for w in l_linked.warnings)

    # 5. pre_commit_skill_gate kiểm tra subskills/*/SKILL.md (trừ skill-creator) khi staged
    ws_sub = tmp_path / "ws_sub" / ".agents" / "skills" / "parent-sk"
    (ws_sub / "references").mkdir(parents=True, exist_ok=True)
    (ws_sub / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (ws_sub / "SKILL.md").write_text(
        "---\nname: parent-sk\nversion: 5.0.0\n"
        'description: "Parent skill. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3"\n---\n'
        "<identity>P</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    bad_sub = ws_sub / "subskills" / "bad-sub"
    (bad_sub / "scripts").mkdir(parents=True, exist_ok=True)
    (bad_sub / "SKILL.md").write_text(
        "---\nname: bad-sub\nuser-invocable: false\ndescription: \"Sub test. Dùng khi test. Không dùng sản xuất.\"\n---\n<identity>S</identity>\n",
        encoding="utf-8",
    )
    sub_py = bad_sub / "scripts" / "helper.py"
    sub_py.write_text("print('hi')\n", encoding="utf-8")
    gate_sub = pcgate.validate_files([sub_py], strict_v5=True)
    assert not gate_sub["passed"]
    assert "bad-sub" in gate_sub["skills_checked"]
    assert any("[bad-sub]" in e for e in gate_sub["errors"])

    # 6. audit_skill_or_agent quét subskill_reports, chặn thiếu target_skill/strict_v5, và MAX_FIX_ROUNDS = 3 circuit breaker
    aud_res = auditor.run_audit(ws_sub, None, strict_v5=True, emit_blind_prompts=False, run_tests=False, probe_cli=False)
    assert aud_res["tier1_verdict"] == "FAIL"
    assert len(aud_res["subskill_reports"]) == 1
    assert aud_res["total_errors"] >= 1

    clean_v = [
        {"aspect": "routing_and_contract", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "5tier_allocation_and_graph", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "hard_invariants_and_safety", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    res_miss_t = auditor.aggregate_and_verify_aspect_verdicts(
        ws_sub, None, clean_v, min_aspects=4, tier1_report={"tier1_verdict": "PASS", "skill_report": {"strict_v5": True}}
    )
    assert "TIER1_TARGET_MISSING" in res_miss_t["tier1_gate_failures"]
    res_non_strict = auditor.aggregate_and_verify_aspect_verdicts(
        ws_sub, None, clean_v, min_aspects=4, tier1_report={"target_skill": str(ws_sub), "tier1_verdict": "PASS", "skill_report": {"strict_v5": False}}
    )
    assert "TIER1_STRICT_V5_REQUIRED" in res_non_strict["tier1_gate_failures"]

    # Circuit breaker CLI --fix-round 4 > MAX_FIX_ROUNDS (3)
    auditor_script = SKILL_DIR / "subskills" / "skill-agent-auditor" / "scripts" / "audit_skill_or_agent.py"
    v_file = tmp_path / "v_cb.json"
    t1_file = tmp_path / "t1_cb.json"
    v_file.write_text(json.dumps(clean_v), encoding="utf-8")
    t1_file.write_text(json.dumps({"target_skill": str(ws_sub), "tier1_verdict": "PASS", "skill_report": {"strict_v5": True}}), encoding="utf-8")
    proc_cb = subprocess.run(
        [sys.executable, str(auditor_script), "--path", str(ws_sub), "--verify-verdicts", str(v_file), "--tier1-report", str(t1_file), "--fix-round", "4", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc_cb.returncode == 1
    cb_json = json.loads(proc_cb.stdout)
    assert cb_json["circuit_breaker_triggered"] is True
    assert cb_json["escalate_to"] == ["maintainer", "owner"]
    assert cb_json["final_verdict"] == "ITERATE_REQUIRED"

    # 7. audit_fanout_workflow.py mặc định require_tests=True và truyền --fix-round
    wf_fanout_src = (SKILL_DIR / "subskills" / "skill-agent-auditor" / "workflows" / "audit_fanout_workflow.py").read_text(encoding="utf-8")
    assert 'args.get("require_tests", True)' in wf_fanout_src
    assert '"--fix-round"' in wf_fanout_src


def test_six_aspects_postfix_p0_p1_p2_regressions(tmp_path: Path, capsys):
    import ast
    import asyncio
    import inspect
    import os
    import subprocess

    # 1. [P0] skills_owned inline YAML arrays (quoted/single-quoted/unquoted) & multiline parity across ALL owned skills
    ws_own = tmp_path / "ws_own"
    (ws_own / "shared_skills" / "sk-vault").mkdir(parents=True, exist_ok=True)
    (ws_own / ".agents" / "skills" / "sk-ag").mkdir(parents=True, exist_ok=True)
    (ws_own / "shared_skills" / "sk-vault" / "SKILL.md").write_text(
        "---\nname: sk-vault\nversion: 5.0.0\ndescription: \"Test. Dùng khi test. Không dùng thật.\"\n---\n",
        encoding="utf-8",
    )
    (ws_own / ".agents" / "skills" / "sk-ag" / "SKILL.md").write_text(
        "---\nname: sk-ag\nversion: 4.0.0\ndescription: \"Test. Dùng khi test. Không dùng thật.\"\n---\n",
        encoding="utf-8",
    )
    off_own = ws_own / "workspace_ops" / "offices" / "Agent_Own"
    off_own.mkdir(parents=True, exist_ok=True)

    def _jd_text(owned_yaml: str) -> str:
        return (
            "---\n"
            "id: DOC-OWN\nagent_id: T-99\nalias: '@Own'\ntitle: 'Own'\ndomain: '01'\nstatus: active\nversion: '5.0.0'\n"
            f"{owned_yaml}\n"
            "---\n"
            "<identity>Own</identity>\n<autonomy_scope>\ncan_decide: [a]\nmust_escalate: [b]\n</autonomy_scope>\n"
            "<tool_bag>cli</tool_bag>\n<interaction_contract>bàn giao</interaction_contract>\n"
            "<environment_and_paths>local</environment_and_paths>\n<wakeup_and_schedule>on-demand</wakeup_and_schedule>\n"
            "<redlines_and_quality_bar>ok</redlines_and_quality_bar>\n"
        )

    for ok_yaml in ("skills_owned: [\"sk-vault\"]", "skills_owned: ['sk-vault']", "skills_owned: [sk-vault]", "skills_owned:\n  - sk-vault"):
        jd_p = off_own / "JD.md"
        jd_p.write_text(_jd_text(ok_yaml), encoding="utf-8")
        jl_ok = lsp.AgentJDLinter(str(jd_p), strict_v5=True)
        assert jl_ok.lint_all(quiet=True), f"Failed for {ok_yaml}: {jl_ok.errors}"
        assert any("[OFFICE-SKILL-SYNC]" in p and "sk-vault" in p for p in jl_ok.passes)

    for bad_yaml in ('skills_owned: ["sk-vault", "sk-ag"]', "skills_owned:\n  - sk-vault\n  - sk-ag"):
        jd_p = off_own / "JD.md"
        jd_p.write_text(_jd_text(bad_yaml), encoding="utf-8")
        jl_bad = lsp.AgentJDLinter(str(jd_p), strict_v5=True)
        assert not jl_bad.lint_all(quiet=True)
        assert any("[OFFICE-SKILL-SYNC]" in e and "sk-ag" in e for e in jl_bad.errors)

    # 2. [P0] cc.type deterministic routing + symmetric aspect checks + 2+6A prose exemption
    # 2a. cc.type="workflow" + <office_gateway> -> [Conflicting Workflow / Fake Agent], is_virtual_employee=False
    wf_fake = tmp_path / "wf_fake_gw"
    (wf_fake / "references").mkdir(parents=True, exist_ok=True)
    (wf_fake / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (wf_fake / "SKILL.md").write_text(
        "---\nname: wf-fake-gw\nversion: 5.0.0\n"
        'description: "Workflow fake agent. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.type: "workflow"\n  cc.aspects: "3,5"\n---\n'
        "<identity>WF</identity>\n"
        "<office_gateway>\n- [JD.md](JD.md)\n</office_gateway>\n"
        "<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_wf_gw = lsp.SkillLinter(str(wf_fake), strict_v5=True)
    assert not l_wf_gw.lint_all(quiet=True)
    assert l_wf_gw.is_virtual_employee is False
    assert any("[Conflicting Workflow / Fake Agent]" in e for e in l_wf_gw.errors)

    # 2b. cc.type="skill" with Aspect 5 -> [Conflicting Aspect 5] & cc.type="agent" without markers -> [Fake Aspect 7 / Fake Agent]
    sk_type5 = tmp_path / "sk_type5"
    (sk_type5 / "references").mkdir(parents=True, exist_ok=True)
    (sk_type5 / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (sk_type5 / "SKILL.md").write_text(
        "---\nname: sk-type5\nversion: 5.0.0\n"
        'description: "Skill conflicting 5. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.type: "skill"\n  cc.aspects: "3,6"\n---\n'
        "<identity>S</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_sk5 = lsp.SkillLinter(str(sk_type5), strict_v5=True)
    assert not l_sk5.lint_all(quiet=True)
    assert l_sk5.is_virtual_employee is False
    assert any("[Conflicting Aspect 6]" in e for e in l_sk5.errors)

    ag_nomark = tmp_path / "ag_nomark"
    (ag_nomark / "references").mkdir(parents=True, exist_ok=True)
    (ag_nomark / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (ag_nomark / "SKILL.md").write_text(
        "---\nname: ag-nomark\nversion: 5.0.0\n"
        'description: "Fake agent. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.type: "agent"\n  cc.aspects: "3,6"\n---\n'
        "<identity>A</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_ag_nm = lsp.SkillLinter(str(ag_nomark), strict_v5=True)
    assert not l_ag_nm.lint_all(quiet=True)
    assert l_ag_nm.is_virtual_employee is False
    assert any("[Fake Aspect 6 / Fake Agent]" in e for e in l_ag_nm.errors)
    assert any("[Fake Aspect 6]" in e for e in l_ag_nm.errors)

    # 2c. [Fake Aspect 4], [Undeclared Aspect 3], [Redundant Aspect 7], [6B Requires Aspect 5]
    sk_u2_f3 = tmp_path / "sk_u2_f3"
    (sk_u2_f3 / "references").mkdir(parents=True, exist_ok=True)
    (sk_u2_f3 / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (sk_u2_f3 / "SKILL.md").write_text(
        "---\nname: sk-u2-f3\nversion: 5.0.0\n"
        'description: "Missing 3 fake 4. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "4"\n---\n'
        "<identity>X</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_u2_f3 = lsp.SkillLinter(str(sk_u2_f3), strict_v5=True)
    assert not l_u2_f3.lint_all(quiet=True)
    assert any("[Undeclared Aspect 3]" in e for e in l_u2_f3.errors)
    assert any("[Fake Aspect 4]" in e for e in l_u2_f3.errors)

    _, _, red6_errs = lsp._parse_aspects_spec("2,3,4,6,7,7A")
    assert any("[Redundant Aspect 7]" in e for e in red6_errs)

    sk_6b_no5 = tmp_path / "sk_6b_no5"
    (sk_6b_no5 / "references").mkdir(parents=True, exist_ok=True)
    (sk_6b_no5 / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (sk_6b_no5 / "SKILL.md").write_text(
        "---\nname: sk-6b-no5\nversion: 5.0.0\n"
        'description: "6B without 5. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "3,7B"\n---\n'
        "<identity>S</identity>\n<trigger_routing>Gọi `invoke_subagent` tại [g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_6b_no5 = lsp.SkillLinter(str(sk_6b_no5), strict_v5=True)
    assert not l_6b_no5.lint_all(quiet=True)
    assert any("[7B Requires Aspect 6]" in e for e in l_6b_no5.errors)

    # 2d. Pure-prose 2+6A skill (no scripts/) keeps scripts/ exemption with 0 errors and 0 Lớp 4 warnings
    prose_2_6a = tmp_path / "prose_2_6a"
    (prose_2_6a / "references").mkdir(parents=True, exist_ok=True)
    (prose_2_6a / "templates").mkdir(parents=True, exist_ok=True)
    (prose_2_6a / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (prose_2_6a / "templates" / "t.md").write_text("# T\n", encoding="utf-8")
    (prose_2_6a / "SKILL.md").write_text(
        "---\nname: prose-2-6a\nversion: 5.0.0\n"
        'description: "Thuần văn bản đa subagent. Dùng khi phản biện. Không dùng chạy mã."\n'
        'metadata:\n  cc.aspects: "3,7A"\n---\n'
        "<identity>P</identity>\n<trigger_routing>Gọi `invoke_subagent` theo [g.md](references/g.md) và [t.md](templates/t.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    l_p26a = lsp.SkillLinter(str(prose_2_6a), strict_v5=True)
    assert l_p26a.lint_all(quiet=True), l_p26a.errors
    assert l_p26a.is_scripts_exempt is True
    assert not any("Lớp 4 (scripts/)" in w for w in l_p26a.warnings)

    # 3. [P1] simulate_skills_budget pins core skills before shortest-first non-core eviction
    bud_dir = tmp_path / "bud_skills"
    bud_dir.mkdir(parents=True, exist_ok=True)
    for cname in sorted(lsp.CORE_PINNED_SKILLS):
        cd = bud_dir / cname
        cd.mkdir()
        (cd / "SKILL.md").write_text(
            f"---\nname: {cname}\ndescription: \"{'K' * 120} Dùng khi cần. Không dùng bừa.\"\n---\n",
            encoding="utf-8",
        )
    for idx in range(25):
        nd = bud_dir / f"z-{idx:02d}"
        nd.mkdir()
        (nd / "SKILL.md").write_text(
            f"---\nname: z-{idx:02d}\ndescription: \"Short. Dùng khi test. Không dùng.\"\n---\n",
            encoding="utf-8",
        )
    bud = lsp.simulate_skills_budget([bud_dir], hard_limit=2200, target_limit=1800)
    for cname in lsp.CORE_PINNED_SKILLS:
        assert cname not in bud["evicted"], f"Core skill {cname} was evicted!"
    assert len(bud["evicted"]) > 0

    # 4. [P1] legacy_tier_map monotonicity, LIBRARY_WARN_LINES strict when cc.aspects declared, & Cron self-healing gate
    for tier_val, expected_asp in ((0, []), (1, [2]), (2, [2, 3]), (3, [2, 3, 4]), (4, [2, 3, 4, 5])):
        t_dir = tmp_path / f"leg_{tier_val}"
        (t_dir / "references").mkdir(parents=True, exist_ok=True)
        (t_dir / "references" / "g.md").write_text("# G\n", encoding="utf-8")
        (t_dir / "SKILL.md").write_text(
            f"---\nname: leg-{tier_val}\nversion: 5.0.0\ndescription: \"Leg. Dùng khi test. Không dùng thật.\"\nmetadata:\n  cc.maturity_tier: {tier_val}\n---\n<identity>L</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
            encoding="utf-8",
        )
        l_t = lsp.SkillLinter(str(t_dir), strict_v5=False)
        l_t.lint_all(quiet=True)
        assert l_t.build_aspects_declared == expected_asp

    lib_over_decl = tmp_path / "lib_over_decl"
    (lib_over_decl / "references").mkdir(parents=True, exist_ok=True)
    (lib_over_decl / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    body_310 = "\n".join(f"- Line {i}" for i in range(310))
    (lib_over_decl / "SKILL.md").write_text(
        "---\nname: lib-over-decl\nversion: 5.0.0\ndescription: \"Over 300. Dùng khi test. Không dùng thật.\"\n"
        'metadata:\n  cc.aspects: "3"\n---\n<identity>O</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n' + body_310,
        encoding="utf-8",
    )
    l_over_strict = lsp.SkillLinter(str(lib_over_decl), strict_v5=True)
    assert not l_over_strict.lint_all(quiet=True)
    assert any("[Bảng chuẩn #1]" in e and "300" in e for e in l_over_strict.errors)

    lib_over_leg = tmp_path / "lib_over_leg"
    (lib_over_leg / "references").mkdir(parents=True, exist_ok=True)
    (lib_over_leg / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (lib_over_leg / "SKILL.md").write_text(
        "---\nname: lib-over-leg\nversion: 5.0.0\ndescription: \"Legacy over 300. Dùng khi test. Không dùng thật.\"\n---\n"
        "<identity>O</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n" + body_310,
        encoding="utf-8",
    )
    l_over_leg = lsp.SkillLinter(str(lib_over_leg), strict_v5=True)
    assert l_over_leg.lint_all(quiet=True), l_over_leg.errors
    assert any("[Bảng chuẩn #1]" in w and "300" in w for w in l_over_leg.warnings)

    cron_warn = _make_agent_with_office(
        tmp_path / "cron_warn",
        "cron-warn",
        '  cc.aspects: "2,3,4,5,6"',
        wakeup_text="Chạy định kỳ theo cron 08:00 hàng ngày.",
    )
    l_cw = lsp.SkillLinter(str(cron_warn), strict_v5=True)
    assert l_cw.lint_all(quiet=True)
    assert any("[Cron Self-Healing Gate]" in w for w in l_cw.warnings)

    cron_ok = _make_agent_with_office(
        tmp_path / "cron_ok",
        "cron-ok",
        '  cc.aspects: "2,3,4,5,6"',
        wakeup_text="Chạy định kỳ theo cron 08:00 hàng ngày.",
        extra_body="Khi gặp sự cố dùng `/audit` điều tra, `/plan` sửa và dừng an toàn `/notify-tool` rồi ghi `reports/`.",
    )
    l_co = lsp.SkillLinter(str(cron_ok), strict_v5=True)
    assert l_co.lint_all(quiet=True)
    assert any("[Cron Self-Healing Gate]" in p for p in l_co.passes)

    # 5. [P1] audit_skill_or_agent: auto-resolved --min-aspects, structured --approval-ref, fallback breaker without office, fanout compaction
    ag_audit = _make_agent_with_office(tmp_path / "ag_aud", "ag-aud", '  cc.aspects: "2,3,4,6"')
    four_v = [
        {"aspect": "routing_and_contract", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "5tier_allocation_and_graph", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "hard_invariants_and_safety", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "evidence_tests_and_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    six_v = four_v + [
        {"aspect": "reflection_layers_1_to_4_spine", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
        {"aspect": "reflection_layers_5_to_7_runtime", "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []},
    ]
    ag_t1 = {
        "target_skill": str(ag_audit),
        "tier1_verdict": "PASS",
        "skill_report": {"strict_v5": True, "build_aspects_detected": [2, 3, 4, 6], "cli_telemetry": {"total_scripts": 1}},
        "pytest_report": {"status": "passed"},
    }
    res_ag_4 = auditor.aggregate_and_verify_aspect_verdicts(ag_audit, None, four_v, tier1_report=ag_t1)
    assert res_ag_4["min_aspects"] == 6 and res_ag_4["final_verdict"] == "ITERATE_REQUIRED"
    res_ag_6 = auditor.aggregate_and_verify_aspect_verdicts(ag_audit, None, six_v, tier1_report=ag_t1)
    assert res_ag_6["min_aspects"] == 6 and res_ag_6["final_verdict"] == "SHIP_READY"

    # Aspect 2 static auto-resolves min_aspects=2
    t2_v = four_v[:2]
    t2_t1 = {
        "target_skill": str(prose_2_6a),
        "tier1_verdict": "PASS",
        "skill_report": {"strict_v5": True, "build_aspects_detected": [3], "is_aspect2_speak_only": True, "cli_telemetry": {"total_scripts": 0}},
        "pytest_report": {"status": "missing"},
    }
    res_t2_2 = auditor.aggregate_and_verify_aspect_verdicts(prose_2_6a, None, t2_v, tier1_report=t2_t1)
    assert res_t2_2["min_aspects"] == 2 and res_t2_2["final_verdict"] == "SHIP_READY"

    # --reset-breaker rejects "abc" and accepts "PROP-000101-01"; fallback persistent breaker works when office_dir is None
    auditor_script = SKILL_DIR / "subskills" / "skill-agent-auditor" / "scripts" / "audit_skill_or_agent.py"
    ro_skill = _make_demo_skill(
        tmp_path / "ro_sk",
        script_body="import argparse\np = argparse.ArgumentParser()\np.add_argument('--json', action='store_true')\nif __name__ == '__main__':\n    p.parse_args()\n",
        test_body="def test_fail():\n    assert False\n",
    )
    fallback_log = auditor._fallback_breaker_log_path(ro_skill)
    if fallback_log.exists():
        fallback_log.unlink()
    try:
        for _ in range(3):
            p_f = subprocess.run(
                [sys.executable, str(auditor_script), "--path", str(ro_skill), "--strict-v5", "--skip-cli-probe", "--log-telemetry", "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            assert p_f.returncode == 1
        assert fallback_log.is_file()
        p_trip = subprocess.run(
            [sys.executable, str(auditor_script), "--path", str(ro_skill), "--strict-v5", "--skip-cli-probe", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert p_trip.returncode == 1 and json.loads(p_trip.stdout)["circuit_breaker_triggered"] is True

        p_bad_ref = subprocess.run(
            [sys.executable, str(auditor_script), "--path", str(ro_skill), "--reset-breaker", "--approval-ref", "abc", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert p_bad_ref.returncode == 1 and json.loads(p_bad_ref.stdout)["error"] == "BREAKER_RESET_APPROVAL_REQUIRED"

        (ro_skill / "scripts" / "tests" / "test_cli.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
        p_good_ref = subprocess.run(
            [sys.executable, str(auditor_script), "--path", str(ro_skill), "--strict-v5", "--reset-breaker", "--approval-ref", "PROP-000101-01", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert p_good_ref.returncode == 0 and json.loads(p_good_ref.stdout)["circuit_breaker_triggered"] is False
    finally:
        if fallback_log.exists():
            fallback_log.unlink()

    # audit_fanout_workflow compaction: read-only Aspect 3 skill compacts to 2 branches; system-impact Aspect 3 stays >= 4 branches
    ro_fan = _make_demo_skill(
        tmp_path / "ro_fan",
        script_body="import argparse\np = argparse.ArgumentParser()\np.add_argument('--json', action='store_true')\nif __name__ == '__main__':\n    p.parse_args()\n",
    )
    (ro_fan / "SKILL.md").write_text(
        (ro_fan / "SKILL.md").read_text(encoding="utf-8").replace("  cc.version: 5.0.0", '  cc.version: "5.0.0"\n  cc.aspects: "3,4"'),
        encoding="utf-8",
    )
    sys_fan = _make_demo_skill(tmp_path / "sys_fan")
    (sys_fan / "SKILL.md").write_text(
        (sys_fan / "SKILL.md").read_text(encoding="utf-8").replace("  cc.version: 5.0.0", '  cc.version: "5.0.0"\n  cc.aspects: "3,4"'),
        encoding="utf-8",
    )
    wf_path = SKILL_DIR / "subskills" / "skill-agent-auditor" / "workflows" / "audit_fanout_workflow.py"
    wf_txt = wf_path.read_text(encoding="utf-8")
    repo_root = SKILL_DIR.parents[2] if SKILL_DIR.parents[1].name == ".agents" else SKILL_DIR.parents[1]
    for target_sk, expected_branches in ((ro_fan, 2), (sys_fan, 6)):
        seen_aspects: list[str] = []

        async def _par(items, fn):
            return [fn(it) for it in items]

        def _ag(prompt="", schema=None, role="", type_name="code-reviewer", workspace="inherit"):
            import re as _re
            m = _re.search(r"`([a-z0-9_]+)`\)", prompt)
            asp = m.group(1) if m else "routing_and_contract"
            seen_aspects.append(asp)
            return {"aspect": asp, "verdict": "SHIP_READY", "summary": "OK", "p0": [], "p1": [], "p2": []}

        code_obj = compile(wf_txt, str(wf_path), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
        ns = {
            "__name__": "__main__",
            "args": {"skill_path": str(target_sk), "require_tests": True},
            "phase": lambda *a, **k: None,
            "log": lambda *a, **k: None,
            "parallel": _par,
            "agent": _ag,
        }
        old_cwd = Path.cwd()
        try:
            os.chdir(repo_root)
            capsys.readouterr()
            coro = eval(code_obj, ns)
            if inspect.iscoroutine(coro):
                asyncio.run(coro)
            out_j = json.loads(capsys.readouterr().out)
            assert out_j["overall_verdict"] == "SHIP_READY"
            assert len(seen_aspects) == expected_branches
        finally:
            os.chdir(old_cwd)

    # 6. [P1-P2] References alignment sanity
    ref01 = (SKILL_DIR / "references" / "01_seven_tier_architecture_and_taxonomy.md").read_text(encoding="utf-8")
    ref08 = (SKILL_DIR / "references" / "08_aaif_8_pillar_agent_builder_pipeline.md").read_text(encoding="utf-8")
    ref11 = (SKILL_DIR / "references" / "11_deterministic_cli_invariants_and_runtime_telemetry.md").read_text(encoding="utf-8")
    assert "k = 3" in ref01 and "Agent giả danh" in ref01 and "5 ∧ 6" in ref01 and "3,7A" in ref01
    assert "bắt buộc đi kèm `Khía cạnh 4`" in ref01
    assert "PROP-YYMMDD-NN" in ref08 and "<= 300" in ref08
    assert "k = 3" in ref11 and "office_dir is None" in ref11

    # 7. [Phase 3] Missing skills_owned caught under strict_v5, Gotchas > 7 warn, explicit --min-aspects cannot downgrade Agent floor, and fallback breaker auto-persists without --log-telemetry
    jd_missing_own = off_own / "JD.md"
    jd_missing_own.write_text(_jd_text('skills_owned: ["sk-vault", "missing-typo-skill"]'), encoding="utf-8")
    jl_miss = lsp.AgentJDLinter(str(jd_missing_own), strict_v5=True)
    assert not jl_miss.lint_all(quiet=True)
    assert any("[OFFICE-SKILL-SYNC]" in e and "missing-typo-skill" in e for e in jl_miss.errors)

    gotcha8_dir = tmp_path / "gotcha8"
    (gotcha8_dir / "references").mkdir(parents=True, exist_ok=True)
    (gotcha8_dir / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    gotcha_items_txt = "\n".join(f"{i}. Bay {i}" for i in range(1, 9))
    (gotcha8_dir / "SKILL.md").write_text(
        "---\nname: gotcha8\nversion: 5.0.0\ndescription: \"Gotcha 8. Dùng khi test. Không dùng thật.\"\n"
        'metadata:\n  cc.aspects: "3"\n---\n'
        f"<identity>G</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n{gotcha_items_txt}\n",
        encoding="utf-8",
    )
    l_g8 = lsp.SkillLinter(str(gotcha8_dir), strict_v5=True)
    assert l_g8.lint_all(quiet=True)
    assert any("Gotchas có 8 mục (> 7)" in w for w in l_g8.warnings)

    res_ag_downgrade = auditor.aggregate_and_verify_aspect_verdicts(ag_audit, None, four_v, min_aspects=4, tier1_report=ag_t1)
    assert res_ag_downgrade["min_aspects"] == 6 and res_ag_downgrade["final_verdict"] == "ITERATE_REQUIRED"

    if fallback_log.exists():
        fallback_log.unlink()
    try:
        (ro_skill / "scripts" / "tests" / "test_cli.py").write_text("def test_fail():\n    assert False\n", encoding="utf-8")
        for _ in range(3):
            p_auto = subprocess.run(
                [sys.executable, str(auditor_script), "--path", str(ro_skill), "--strict-v5", "--skip-cli-probe", "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            assert p_auto.returncode == 1
        assert fallback_log.is_file()
        p_auto_trip = subprocess.run(
            [sys.executable, str(auditor_script), "--path", str(ro_skill), "--strict-v5", "--skip-cli-probe", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert p_auto_trip.returncode == 1 and json.loads(p_auto_trip.stdout)["circuit_breaker_triggered"] is True
    finally:
        if fallback_log.exists():
            fallback_log.unlink()


def test_prefix_sibling_circular_regex_and_eval_catalog_micro_f1_pass3(tmp_path: Path):
    """Kiểm chứng 0-mock: không báo giả /<prefix>-sibling và eval_trigger tính Micro-F1, overtrigger & pass^3."""
    import subprocess
    eval_script = SKILL_DIR / "scripts" / "eval_trigger.py"
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    import lint_skill_package as lsp

    # 1. Regex tiền tố anh em: fac-knowledge loại /fac-knowledge-curator KHÔNG bị báo giả DESCRIPTION_CIRCULAR
    an_fk = lsp.analyze_description_quality(
        "Phân tích sâu sách chuyên khảo. Dùng khi bóc tách sách sâu. Không dùng săn tin (/fac-knowledge-curator).",
        skill_name="fac-knowledge",
        is_hub=True,
    )
    assert an_fk["findings"] == [], an_fk["findings"]
    an_fk_self = lsp.analyze_description_quality(
        "Phân tích sâu (/fac-knowledge). Dùng khi bóc tách sách. Không dùng viết bài.",
        skill_name="fac-knowledge",
        is_hub=True,
    )
    assert any(f["code"] == "DESCRIPTION_CIRCULAR" for f in an_fk_self["findings"])

    an_sb = lsp.analyze_description_quality(
        "Nền tảng Supabase DB và Auth. Dùng khi cấu hình Supabase. Không dùng tối ưu truy vấn (/supabase-postgres-best-practices).",
        skill_name="supabase",
    )
    assert an_sb["findings"] == [], an_sb["findings"]

    # Đối xứng hai chiều trên cặp tiền tố anh em không báo lệch giả
    ws_pref = tmp_path / "ws_pref"
    for nm, desc_txt in [
        ("fac-knowledge", "Rã sách sâu. Dùng khi phân tích sách. Không dùng săn tin (/fac-knowledge-curator)."),
        ("fac-knowledge-curator", "Thu thập tin hằng ngày. Dùng khi quản trị tin. Không dùng rã sách (/fac-knowledge)."),
    ]:
        (ws_pref / nm).mkdir(parents=True)
        (ws_pref / nm / "SKILL.md").write_text(
            f'---\nname: {nm}\nversion: 5.0.0\ndescription: "{desc_txt}"\nmetadata:\n  cc.aspects: "3"\n---\n# {nm}\n',
            encoding="utf-8",
        )
    pref_rep = lsp.audit_description_portfolio([ws_pref])
    assert pref_rep["all_clean"] is True, pref_rep
    assert pref_rep["asymmetric_exclusions"] == []

    # 2. eval_trigger.py --catalog --predictions nhiều lượt: Micro-F1, pass^3 & none_overtrigger_count
    cat_p = tmp_path / "catalog.json"
    cat_p.write_text(json.dumps([{"name": "alpha", "description": "A"}, {"name": "beta", "description": "B"}]), encoding="utf-8")
    cases_p = tmp_path / "cases.json"
    cases_p.write_text(
        json.dumps({
            "cases": [
                {"id": "H1", "split": "holdout", "expected": "alpha", "prompt": "p1"},
                {"id": "H2", "split": "holdout", "expected": "beta", "prompt": "p2"},
                {"id": "H3", "split": "holdout", "expected": "none", "prompt": "p3"},
            ]
        }),
        encoding="utf-8",
    )
    t1 = tmp_path / "t1.json"
    t2 = tmp_path / "t2.json"
    t3 = tmp_path / "t3.json"
    perfect = {"decisions": [{"id": "H1", "predicted": "alpha"}, {"id": "H2", "predicted": "beta"}, {"id": "H3", "predicted": "none"}]}
    for tf in (t1, t2, t3):
        tf.write_text(json.dumps(perfect), encoding="utf-8")
    out_ok = tmp_path / "out_ok.json"
    r_ok = subprocess.run(
        [
            sys.executable, str(eval_script),
            "--catalog", str(cat_p), "--test-cases", str(cases_p), "--split", "holdout",
            "--predictions", str(t1), "--predictions", str(t2), "--predictions", str(t3),
            "--min-f1", "0.90", "--min-pass-k", "0.85", "--output", str(out_ok), "--json",
        ],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r_ok.returncode == 0, r_ok.stdout
    d_ok = json.loads(r_ok.stdout)
    assert d_ok["micro_f1"] == 1.0 and d_ok["pass_k"] == 1.0 and d_ok["none_overtrigger_count"] == 0 and d_ok["trials"] == 3
    assert out_ok.is_file()

    # Trial 3 bị gọi nhầm none -> alpha: giảm micro_f1 & pass_k, tăng none_overtrigger_count và vượt ngưỡng FAIL -> rc=1
    t3.write_text(json.dumps({"decisions": [{"id": "H1", "predicted": "alpha"}, {"id": "H2", "predicted": "beta"}, {"id": "H3", "predicted": "alpha"}]}), encoding="utf-8")
    r_fail = subprocess.run(
        [
            sys.executable, str(eval_script),
            "--catalog", str(cat_p), "--test-cases", str(cases_p), "--split", "holdout",
            "--predictions", str(t1), "--predictions", str(t2), "--predictions", str(t3),
            "--min-f1", "0.95", "--min-pass-k", "0.85", "--json",
        ],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r_fail.returncode == 1
    d_fail = json.loads(r_fail.stdout)
    assert d_fail["none_overtrigger_count"] == 1
    assert d_fail["pass_k"] < 0.85 and d_fail["micro_f1"] < 0.95


def test_overfitting_benchmark_leak_gate_and_zero_false_positives(tmp_path: Path):
    # 1. Skill sạch dùng thuật ngữ hợp lệ (Mode T1, H1..H8) không bị bắt nhầm
    clean_sk = _make_demo_skill(tmp_path / "clean_ws")
    (clean_sk / "references" / "01_guide.md").write_text(
        "# Guide\n\nÁp dụng Mode T1 và kiểm 8 cổng H1–H8 trước khi bàn giao.\n",
        encoding="utf-8",
    )
    (clean_sk / "examples").mkdir(exist_ok=True)
    (clean_sk / "examples" / "sample.md").write_text("Ví dụ PROVEN_T1 mẫu trong examples/ được miễn.\n", encoding="utf-8")
    linter_clean = lsp.SkillLinter(str(clean_sk), strict_v5=True)
    assert linter_clean.lint_all(quiet=True), f"False positive on clean skill: {linter_clean.errors}"

    # 2. Skill bị rò mã đề benchmark (T29) hoặc PROVEN_T1 trong references -> bị REJECTED với OVERFIT_BENCHMARK_LEAK
    leaky_sk = _make_demo_skill(tmp_path / "leaky_ws")
    (leaky_sk / "references" / "01_guide.md").write_text(
        "# Rules\n\nCấm thêm từ khóa sai sự thật tại `T29` hoặc chép từ PROVEN_T1.\n",
        encoding="utf-8",
    )
    linter_leaky = lsp.SkillLinter(str(leaky_sk), strict_v5=True)
    assert linter_leaky.lint_all(quiet=True) is False
    assert any("OVERFIT_BENCHMARK_LEAK" in e for e in linter_leaky.errors), linter_leaky.errors

    # 3. Script có nhánh regex chữ ghép dài >= 7 từ phát cảnh báo OVERFIT_REGEX_ADVISORY qua --audit-overfit
    import subprocess
    (clean_sk / "scripts" / "helper.py").write_text(
        'import re\nPAT = re.compile(r"Before\\s+we\\s+celebrate\\s+too\\s+briskly\\s+here\\s+today")\n',
        encoding="utf-8",
    )
    r_ov = subprocess.run(
        [sys.executable, str(SKILL_DIR / "scripts" / "lint_skill_package.py"), "--audit-overfit", "--path", str(clean_sk), "--strict-v5", "--json"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r_ov.returncode == 0
    d_ov = json.loads(r_ov.stdout)
    assert d_ov["flagged_skills"] and d_ov["flagged_skills"][0]["overfit_regex_advisories"]

    # 4. Mở rộng bắt rò mã VN30/Holdout/Stress mới (PROVEN_V25, FW_S03, (V01, V25), tại S03) nhưng miễn v2.18/Stage 2/H1
    vn_leaky = _make_demo_skill(tmp_path / "vn_leaky")
    (vn_leaky / "references" / "01_guide.md").write_text(
        "# Rules\n\nVí dụ (V01, V25) hoặc FW_S03 hay tại S03 không được lọt.\n",
        encoding="utf-8",
    )
    linter_vn = lsp.SkillLinter(str(vn_leaky), strict_v5=True)
    assert linter_vn.lint_all(quiet=True) is False
    assert any("OVERFIT_BENCHMARK_LEAK" in e for e in linter_vn.errors)

    vn_clean = _make_demo_skill(tmp_path / "vn_clean")
    (vn_clean / "references" / "01_guide.md").write_text(
        "# Guide\n\nPhiên bản v2.18 ở Stage 2 và Tier 1 với tiêu đề (H1) hoàn toàn hợp lệ.\n",
        encoding="utf-8",
    )
    linter_vc = lsp.SkillLinter(str(vn_clean), strict_v5=True)
    assert linter_vc.lint_all(quiet=True), f"False positive on vn_clean: {linter_vc.errors}"


def test_linter_catches_disconnected_workflow_hardcoded_prompts(tmp_path: Path):
    # 1. Workflow viết cứng >= 400 ký tự nhưng KHÔNG tham chiếu SKILL.md -> bị bắt [Workflow Harness] ở --strict-v5
    bad_sk = _make_demo_skill(tmp_path / "bad_wf_ws")
    (bad_sk / "workflows").mkdir(exist_ok=True)
    long_rule = "Quy tắc viết cứng dài dòng hoàn toàn tách rời khỏi tài liệu gốc của kỹ năng. " * 10
    (bad_sk / "workflows" / "bad_wf.py").write_text(
        "import shutil\n"
        "python_exe = shutil.which('python')\n"
        f"PROMPT = {long_rule!r}\n"
        "res = await agent(role='Bad', prompt=PROMPT, schema={'type': 'string'})\n",
        encoding="utf-8",
    )
    linter_bad = lsp.SkillLinter(str(bad_sk), strict_v5=True)
    assert linter_bad.lint_all(quiet=True) is False
    assert any("[Workflow Harness]" in e for e in linter_bad.errors), linter_bad.errors

    # 2. Workflow mỏng tham chiếu SKILL.md + workflow truyền prompt từ CLI (item['prompt']) -> PASS sạch
    good_sk = _make_demo_skill(tmp_path / "good_wf_ws")
    (good_sk / "workflows").mkdir(exist_ok=True)
    (good_sk / "workflows" / "good_wf.py").write_text(
        "import shutil\n"
        "python_exe = shutil.which('python')\n"
        "res = await agent(role='Good', prompt='Đọc SKILL.md và references/01_guide.md để xử lý tác vụ.', schema={'type': 'string'})\n",
        encoding="utf-8",
    )
    (good_sk / "workflows" / "cli_wf.py").write_text(
        "import shutil\n"
        "python_exe = shutil.which('python')\n"
        "prompts = [{'role': 'R', 'prompt': 'loaded_from_cli'}]\n"
        "res = await parallel(prompts, lambda item: agent(prompt=item['prompt'], schema={'type': 'string'}, role=item['role']))\n",
        encoding="utf-8",
    )
    linter_good = lsp.SkillLinter(str(good_sk), strict_v5=True)
    assert linter_good.lint_all(quiet=True), f"Unexpected errors: {linter_good.errors}"
    assert not any("[Workflow Harness]" in m or "[Workflow Prompt Bloat]" in m for m in linter_good.errors + linter_good.warnings)


def test_init_skill_dry_run_planned_files_and_aspect_validation(tmp_path: Path):
    import subprocess

    init_script = SKILL_DIR / "scripts" / "init_skill.py"

    for skill_name, aspects, expect_cli in (
        ("contract-asp3", "3", False),
        ("contract-asp4", "4", True),
    ):
        dry_proc = subprocess.run(
            [sys.executable, str(init_script), skill_name, "--path", str(tmp_path), "--aspects", aspects, "--dry-run", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert dry_proc.returncode == 0, dry_proc.stderr
        dry_payload = json.loads(dry_proc.stdout)
        planned = sorted(dry_payload["planned_files"])
        slug = skill_name.replace("-", "_")
        cli_rel = f"scripts/{slug}_cli.py"
        if expect_cli:
            assert cli_rel in planned
        else:
            assert cli_rel not in planned

        real_proc = subprocess.run(
            [sys.executable, str(init_script), skill_name, "--path", str(tmp_path), "--aspects", aspects, "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert real_proc.returncode == 0, real_proc.stderr
        real_payload = json.loads(real_proc.stdout)
        assert sorted(real_payload["files"]) == planned

        target_dir = tmp_path / skill_name
        written_files = sorted(
            p.relative_to(target_dir).as_posix()
            for p in target_dir.rglob("*")
            if p.is_file()
        )
        assert written_files == planned

    for bad_aspects in ("7,7A", "7,7B", "7B"):
        err_proc = subprocess.run(
            [sys.executable, str(init_script), "bad-aspect-demo", "--path", str(tmp_path), "--aspects", bad_aspects, "--dry-run", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert err_proc.returncode == 1
        err_payload = json.loads(err_proc.stdout)
        assert err_payload["status"] == "error"
        assert "{1..7,7A,7B}" in err_payload["error_hint"]


def test_skill_changelog_lint_modes(tmp_path: Path):
    # 1. Missing CHANGELOG.md -> WARN (APPROVED under strict_v5=True), ERROR under strict_changelog=True
    sk_miss = _make_demo_skill(tmp_path / "miss")
    l_miss = lsp.SkillLinter(str(sk_miss), strict_v5=True)
    assert l_miss.lint_all(quiet=True) is True
    assert any("[CHANGELOG]" in w for w in l_miss.warnings)

    l_miss_strict = lsp.SkillLinter(str(sk_miss), strict_v5=True, strict_changelog=True)
    assert l_miss_strict.lint_all(quiet=True) is False
    assert any("[CHANGELOG]" in e for e in l_miss_strict.errors)

    # 2. Valid Keep-a-Changelog CHANGELOG.md -> PASS, no [Orphan Root Doc] warning, passes --strict-changelog
    cl_file = sk_miss / "CHANGELOG.md"
    cl_file.write_text(
        "# Changelog\n\n## [1.0.0] - 2026-12-18\n### Added\n- Initial skill release.\n",
        encoding="utf-8",
    )
    l_ok = lsp.SkillLinter(str(sk_miss), strict_v5=True, strict_changelog=True)
    assert l_ok.lint_all(quiet=True), f"Unexpected errors: {l_ok.errors}"
    assert not any("[Orphan Root Doc]" in w for w in l_ok.warnings)
    assert any("[CHANGELOG]" in p for p in l_ok.passes)

    # 3. Missing ### Added/Changed/Fixed section (with version + bullet) -> WARN default, ERROR under strict_changelog
    cl_file.write_text("# Changelog\n\n## 0.1.0 - 2026-12-18\n- Legacy note\n", encoding="utf-8")
    l_leg = lsp.SkillLinter(str(sk_miss), strict_v5=True)
    assert l_leg.lint_all(quiet=True) is True
    assert any("[CHANGELOG]" in w for w in l_leg.warnings)

    l_leg_strict = lsp.SkillLinter(str(sk_miss), strict_v5=True, strict_changelog=True)
    assert l_leg_strict.lint_all(quiet=True) is False
    assert any("[CHANGELOG]" in e for e in l_leg_strict.errors)

    # 4. Severely broken CHANGELOG.md (missing version heading / empty) -> ERROR even without strict_changelog
    cl_file.write_text("# Changelog\nNo version heading here.\n", encoding="utf-8")
    l_bad = lsp.SkillLinter(str(sk_miss), strict_v5=False)
    assert l_bad.lint_all(quiet=True) is False
    assert any("[CHANGELOG]" in e for e in l_bad.errors)










