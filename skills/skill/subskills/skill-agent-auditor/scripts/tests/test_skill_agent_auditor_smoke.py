#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local smoke tests (0 mocks, tmp_path) for skill-agent-auditor."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

AUDITOR_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
AUDITOR_CLI = AUDITOR_SCRIPTS_DIR / "audit_skill_or_agent.py"

if str(AUDITOR_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(AUDITOR_SCRIPTS_DIR))

import audit_skill_or_agent as auditor  # noqa: E402


def _make_ro_skill(root: Path, name: str = "ro-smoke", aspects: str = "2,3") -> Path:
    sk = root / name
    (sk / "references").mkdir(parents=True, exist_ok=True)
    (sk / "scripts" / "tests").mkdir(parents=True, exist_ok=True)
    (sk / "references" / "g.md").write_text("# Guide\n", encoding="utf-8")
    (sk / "scripts" / "cli.py").write_text(
        "import argparse\np = argparse.ArgumentParser()\np.add_argument('--json', action='store_true')\nif __name__ == '__main__':\n    p.parse_args()\n",
        encoding="utf-8",
    )
    (sk / "scripts" / "tests" / "test_cli.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    (sk / "SKILL.md").write_text(
        f"---\nname: {name}\nversion: 5.0.0\n"
        'description: "Smoke test skill. Dùng khi test. Không dùng sản xuất."\n'
        f'metadata:\n  cc.aspects: "{aspects}"\n---\n'
        "<identity>Smoke</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    return sk


def test_auditor_cli_help_and_approval_ref_regex():
    p_help = subprocess.run([sys.executable, str(AUDITOR_CLI), "--help"], capture_output=True, text=True, encoding="utf-8")
    assert p_help.returncode == 0
    assert "--verify-verdicts" in p_help.stdout

    assert auditor.APPROVAL_REF_RE.match("PROP-000101-01")
    assert auditor.APPROVAL_REF_RE.match("CEO-APPROVED")
    assert auditor.APPROVAL_REF_RE.match("RM-RESET-99")
    assert not auditor.APPROVAL_REF_RE.match("abc")
    assert not auditor.APPROVAL_REF_RE.match("OK")


def test_resolve_min_aspects_floor_cannot_downgrade_agent(tmp_path: Path):
    ag = tmp_path / "ag_floor"
    (ag / "references").mkdir(parents=True, exist_ok=True)
    (ag / "references" / "g.md").write_text("# G\n", encoding="utf-8")
    (ag / "SKILL.md").write_text(
        "---\nname: ag-floor\nversion: 5.0.0\n"
        'description: "Agent floor test. Dùng khi test. Không dùng sản xuất."\n'
        'metadata:\n  cc.aspects: "2,3,4,6"\n---\n'
        "<identity>A</identity>\n<office_gateway>[JD.md](JD.md)</office_gateway>\n"
        "<trigger_routing>[g.md](references/g.md)</trigger_routing>\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    t1_ag = {
        "target_skill": str(ag),
        "tier1_verdict": "PASS",
        "skill_report": {"strict_v5": True, "build_aspects_detected": [2, 3, 4, 6], "cli_telemetry": {"total_scripts": 0}},
    }
    assert auditor.resolve_min_aspects(ag, None, tier1_report=t1_ag, explicit_min_aspects=4) == 6
    assert auditor.resolve_min_aspects(ag, None, tier1_report=t1_ag, explicit_min_aspects=None) == 6

    ro = _make_ro_skill(tmp_path, "ro-floor", aspects="3,4")
    assert auditor.resolve_min_aspects(ro, None, explicit_min_aspects=None) == 4


def test_fallback_breaker_auto_persists_without_log_telemetry(tmp_path: Path):
    ro = _make_ro_skill(tmp_path, "ro-auto-cb", aspects="3,4")
    (ro / "scripts" / "tests" / "test_cli.py").write_text("def test_fail():\n    assert False\n", encoding="utf-8")
    fb_log = auditor._fallback_breaker_log_path(ro)
    if fb_log.exists():
        fb_log.unlink()
    try:
        for _ in range(3):
            proc = subprocess.run(
                [sys.executable, str(AUDITOR_CLI), "--path", str(ro), "--strict-v5", "--skip-cli-probe", "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            assert proc.returncode == 1
        assert fb_log.is_file()
        proc_trip = subprocess.run(
            [sys.executable, str(AUDITOR_CLI), "--path", str(ro), "--strict-v5", "--skip-cli-probe", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert proc_trip.returncode == 1
        assert json.loads(proc_trip.stdout)["circuit_breaker_triggered"] is True
    finally:
        if fb_log.exists():
            fb_log.unlink()


def test_app_wrapper_hygiene_skips_non_wrapper_skill(tmp_path: Path):
    ro = _make_ro_skill(tmp_path, "static-smoke", aspects="3")
    hyg = auditor.check_app_wrapper_hygiene(ro)
    assert hyg["applicable"] is False
    assert hyg["warnings"] == []


def test_app_wrapper_hygiene_allows_14_grouped_verbs_without_false_cap(tmp_path: Path):
    sk = _make_ro_skill(tmp_path, "wrapper-14-ok", aspects="3,4")
    verbs = "|".join(f"domain{i}" for i in range(1, 15))
    (sk / "SKILL.md").write_text(
        f"---\nname: wrapper-14-ok\nversion: 5.2.0\n"
        'description: "Wrapper test skill. Dùng khi test. Không dùng sản xuất."\n'
        f'argument-hint: "[{verbs}]"\n'
        'metadata:\n  cc.aspects: "2,3"\n  cc.wrapper_type: "live-state"\n---\n'
        "<identity>Wrapper</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n"
        "## Vận hành\nĐọc --help 2 cấp trước khi gọi lệnh.\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    hyg = auditor.check_app_wrapper_hygiene(sk)
    assert hyg["applicable"] is True
    assert hyg["verb_family_count"] == 14
    assert hyg["warnings"] == []


def test_app_wrapper_hygiene_flags_flat_command_bloat_and_layer_mixing(tmp_path: Path):
    sk = _make_ro_skill(tmp_path, "wrapper-smoke", aspects="3,4")
    verbs = "|".join(f"cmd{i}" for i in range(1, 23))
    (sk / "SKILL.md").write_text(
        f"---\nname: wrapper-smoke\nversion: 5.2.0\n"
        'description: "Wrapper test skill. Dùng khi test. Không dùng sản xuất."\n'
        f'argument-hint: "[{verbs}]"\n'
        'metadata:\n  cc.aspects: "2,3"\n  cc.wrapper_type: "live-state"\n---\n'
        "<identity>Wrapper</identity>\n<trigger_routing>[g.md](references/g.md)</trigger_routing>\n"
        "## Quy chuẩn giọng văn\nGiữ giọng văn thân mật và khẩu ngữ tự nhiên.\n## Gotchas\n1. OK.\n",
        encoding="utf-8",
    )
    hyg = auditor.check_app_wrapper_hygiene(sk)
    assert hyg["applicable"] is True
    assert hyg["wrapper_type"] == "live-state"
    assert hyg["verb_family_count"] >= 22
    assert any("App-Wrapper Flat Command Bloat" in w for w in hyg["warnings"])
    assert any("App-Wrapper Layer Mixing" in w for w in hyg["warnings"])
