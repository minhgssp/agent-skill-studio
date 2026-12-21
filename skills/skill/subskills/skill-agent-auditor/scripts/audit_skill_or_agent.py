#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_skill_or_agent.py — Tầng 1 Cơ học của skill-agent-auditor (v5.0)
Chạy kiểm định tĩnh v5.0 trên gói Skill + Văn phòng Sống 5 hồ sơ,
chạy thực nghiệm pytest (-p no:asyncio) & probe --help cho CLI, đọc runtime telemetry,
và xuất cặp Blind Judge Prompts (--emit-blind-prompts, tùy chọn --with-reflection) cho Tầng 2.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_SCRIPTS_DIR = SCRIPT_DIR.parents[2] / "scripts"
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

import lint_skill_package as lsp  # noqa: E402


def _make_finding_schema() -> Dict[str, Any]:
    return {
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
    }


ASPECT_OUTPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "required": ["aspect", "verdict", "p0", "p1", "p2", "summary"],
    "properties": {
        "aspect": {"type": "string"},
        "verdict": {"type": "string", "enum": ["SHIP_READY", "ITERATE_REQUIRED"]},
        "summary": {"type": "string"},
        "p0": _make_finding_schema(),
        "p1": _make_finding_schema(),
        "p2": _make_finding_schema(),
    },
}


def check_living_office_v5(office_dir: Path, strict_v5: bool = False) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    passes: List[str] = []

    if not office_dir.exists() or not office_dir.is_dir():
        return {
            "office": str(office_dir),
            "errors": [f"Thư mục Văn phòng không tồn tại: {office_dir}"],
            "warnings": [],
            "passes": [],
            "jd_report": None,
        }

    def _flag(msg: str):
        if strict_v5:
            errors.append(msg)
        else:
            warnings.append(msg)

    # 1. Kiểm tra 5 hồ sơ sống v5.0
    required_files = ["JD.md", "Memory.md", "ToDo.md", "handoff.md"]
    for rf in required_files:
        p = office_dir / rf
        if not p.is_file():
            _flag(f"Văn phòng thiếu hồ sơ v5.0: {rf}")
        else:
            passes.append(f"Có hồ sơ sống: {rf}")

    reports_dir = office_dir / "reports"
    if not reports_dir.is_dir():
        _flag("Văn phòng thiếu thư mục reports/.")
    else:
        passes.append("Có thư mục reports/.")

    # 2. Memory.md <= 150 dòng
    mem_p = office_dir / "Memory.md"
    if mem_p.is_file():
        mem_lines = len(mem_p.read_text(encoding="utf-8", errors="ignore").splitlines())
        if mem_lines > 150:
            _flag(f"Memory.md vượt ngưỡng 150 dòng ({mem_lines} dòng).")
        else:
            passes.append(f"Memory.md gọn {mem_lines}/150 dòng.")

    # 3. ToDo.md: chấp nhận pointer đọc-chỉ trỏ về /taskos hoặc Reader-First (0 [x] trong mục việc đang mở)
    todo_p = office_dir / "ToDo.md"
    if todo_p.is_file():
        todo_text = todo_p.read_text(encoding="utf-8", errors="ignore")
        todo_lines = todo_text.splitlines()
        done_in_open = []
        in_done_section = False
        for idx, line in enumerate(todo_lines, 1):
            if re.match(r"^#{1,3}\s+.*(đã xong|hoàn thành|archive|lịch sử|completed)", line, re.IGNORECASE):
                in_done_section = True
            elif re.match(r"^#{1,3}\s+", line):
                in_done_section = False
            if not in_done_section and re.match(r"^\s*-\s*\[[xX]\]", line):
                done_in_open.append(idx)
        is_taskos_pointer = bool(
            re.search(r"(?:^|\W)/taskos(?:\W|$)|task_registry\.db\.enc", todo_text)
        )
        if is_taskos_pointer and not done_in_open:
            passes.append("ToDo.md đạt chuẩn pointer đọc-chỉ trỏ /taskos (hợp lệ 100%).")
        elif done_in_open:
            _flag(
                f"ToDo.md chưa chuẩn Reader-First: còn {len(done_in_open)} dòng [x] nằm trong mục việc đang mở (dòng {done_in_open[:5]})."
            )
        else:
            passes.append("ToDo.md đạt chuẩn Reader-First (0 [x] trong mục việc đang mở).")

    # 4. JD.md Lint v5.0
    jd_report = None
    jd_p = office_dir / "JD.md"
    if jd_p.is_file():
        jdl = lsp.AgentJDLinter(str(jd_p), strict_v5=strict_v5)
        jdl.lint_all(quiet=True)
        jd_report = jdl.to_dict()
        errors.extend(jdl.errors)
        warnings.extend(jdl.warnings)
        passes.extend(jdl.passes)

    return {
        "office": str(office_dir),
        "passes": passes,
        "warnings": warnings,
        "errors": errors,
        "jd_report": jd_report,
    }


def run_skill_pytest(skill_dir: Path, timeout_sec: int = 120, include_vendor_tests: bool = False) -> Dict[str, Any]:
    """Tìm và chạy thực tế test_*.py trong gói bằng pytest -p no:asyncio (mặc định tách thư viện upstream skill-creator)."""
    def _is_vendor_path(p: Path) -> bool:
        try:
            rel_parts = p.relative_to(skill_dir).parts
        except ValueError:
            rel_parts = p.parts
        return "skill-creator" in rel_parts or "UPSTREAM_VENDOR" in rel_parts

    test_files = sorted(
        p
        for p in skill_dir.rglob("test_*.py")
        if "__pycache__" not in p.parts
        and ".pytest_cache" not in p.parts
        and (include_vendor_tests or not _is_vendor_path(p))
    )
    if not test_files:
        return {
            "status": "missing",
            "test_files": [],
            "returncode": None,
            "summary": "No local test_*.py found",
        }

    grouped: Dict[Path, List[Path]] = {}
    for tf in test_files:
        grouped.setdefault(tf.parent, []).append(tf)

    overall_rc = 0
    failed_summaries: List[str] = []
    passed_summaries: List[str] = []
    for parent_dir, files in grouped.items():
        cmd = [sys.executable, "-m", "pytest", "-p", "no:asyncio", "-q", *[str(f) for f in files]]
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(parent_dir),
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
            )
            rc = proc.returncode
            raw_lines = (proc.stdout + "\n" + proc.stderr).splitlines()
            out_lines = [
                ln.strip()
                for ln in raw_lines
                if ln.strip()
                and "RequestsDependencyWarning" not in ln
                and "warnings.warn(" not in ln
            ]
            tail = " | ".join(out_lines[-3:]) if out_lines else f"exit={rc}"
        except subprocess.TimeoutExpired:
            rc = 124
            tail = f"pytest timed out after {timeout_sec}s"
        entry = f"{parent_dir.relative_to(skill_dir).as_posix()}: {tail}"
        if rc != 0:
            overall_rc = rc
            failed_summaries.append(entry)
        else:
            passed_summaries.append(entry)

    return {
        "status": "passed" if overall_rc == 0 else "failed",
        "test_files": [p.relative_to(skill_dir).as_posix() for p in test_files],
        "returncode": overall_rc,
        "summary": " ; ".join(failed_summaries + passed_summaries),
    }


def probe_cli_help(skill_dir: Path, timeout_sec: int = 10) -> Dict[str, Any]:
    """Chạy --help trên các CLI .py được nêu trong SKILL.md để bắt lỗi import/argparse sớm."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return {"status": "skipped", "probed": [], "passed": [], "failed": []}

    workspace_root = next(
        (p for p in [skill_dir, *skill_dir.parents] if (p / ".agents" / "skills").is_dir()),
        skill_dir,
    )
    text = skill_md.read_text(encoding="utf-8", errors="ignore")
    raw_cmds = re.findall(r"python(?:3)?\s+([\.a-zA-Z0-9_\\/:-]+\.py)", text)

    targets: List[Path] = []
    seen: set[Path] = set()
    for cmd_path in raw_cmds:
        if any(ch in cmd_path for ch in ("<", ">", "*", "{", "}")):
            continue
        if "/" not in cmd_path and "\\" not in cmd_path:
            continue
        cand = (workspace_root / cmd_path).resolve()
        if not cand.is_file():
            cand = (skill_dir / cmd_path).resolve()
        if not cand.is_file() or cand.name.startswith("test_"):
            continue
        if cand in seen:
            continue
        seen.add(cand)
        targets.append(cand)
        if len(targets) >= 15:
            break

    # Mở rộng quét các CLI Python trong scripts/ và subskills/*/scripts/ (trừ skill-creator/tests)
    extra_dirs: List[Path] = []
    if (skill_dir / "scripts").is_dir():
        extra_dirs.append(skill_dir / "scripts")
    sub_root = skill_dir / "subskills"
    if sub_root.is_dir():
        for sub in sorted(sub_root.iterdir()):
            if sub.is_dir() and sub.name != "skill-creator" and (sub / "scripts").is_dir():
                extra_dirs.append(sub / "scripts")
    for sdir in extra_dirs:
        if len(targets) >= 15:
            break
        for py_cand in sorted(sdir.glob("*.py")):
            if py_cand.name.startswith("test_") or py_cand.name == "__init__.py":
                continue
            rcand = py_cand.resolve()
            if rcand in seen:
                continue
            py_txt = rcand.read_text(encoding="utf-8", errors="ignore")
            if ("argparse" in py_txt or "click" in py_txt or "typer" in py_txt) and "__main__" in py_txt:
                seen.add(rcand)
                targets.append(rcand)
                if len(targets) >= 15:
                    break

    probed: List[str] = []
    passed: List[str] = []
    failed: List[Dict[str, Any]] = []

    for script_path in targets:
        rel_label = str(script_path)
        try:
            rel_label = script_path.relative_to(workspace_root).as_posix()
        except ValueError:
            pass
        probed.append(rel_label)
        try:
            proc = subprocess.run(
                [sys.executable, str(script_path), "--help"],
                cwd=str(workspace_root),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
            )
            combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
            if proc.returncode != 0 or "Traceback" in combined:
                tail = " | ".join(ln.strip() for ln in combined.splitlines() if ln.strip())[-240:]
                failed.append({"script": rel_label, "returncode": proc.returncode, "error": tail})
            else:
                passed.append(rel_label)
        except subprocess.TimeoutExpired:
            failed.append({"script": rel_label, "returncode": 124, "error": f"--help timed out after {timeout_sec}s"})

    return {
        "status": "passed" if not failed else "failed",
        "probed": probed,
        "passed": passed,
        "failed": failed,
    }


def inspect_runtime_telemetry(office_dir: Optional[Path]) -> Dict[str, Any]:
    """Đọc nhật ký vận hành thực tế reports/cli_telemetry.jsonl (hoặc reports/telemetry/*.jsonl)."""
    if not office_dir or not office_dir.is_dir():
        return {
            "status": "not_configured",
            "total_runs": 0,
            "hint": "Ghi JSONL chuẩn vào reports/cli_telemetry.jsonl để theo dõi lỗi vận hành thực tế.",
        }

    candidates: List[Path] = []
    main_log = office_dir / "reports" / "cli_telemetry.jsonl"
    if main_log.is_file():
        candidates.append(main_log)
    telemetry_dir = office_dir / "reports" / "telemetry"
    if telemetry_dir.is_dir():
        candidates.extend(sorted(telemetry_dir.glob("*.jsonl")))

    if not candidates:
        return {
            "status": "not_configured",
            "total_runs": 0,
            "hint": "Ghi JSONL chuẩn vào reports/cli_telemetry.jsonl để theo dõi lỗi vận hành thực tế.",
        }

    total_runs = 0
    error_runs = 0
    failed_cmds: Counter[str] = Counter()
    recent_error_codes: List[str] = []

    for fp in candidates:
        for raw_line in fp.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(rec, dict):
                continue
            total_runs += 1
            exit_code = rec.get("exit_code", 0)
            err_code = rec.get("error_code")
            is_err = (isinstance(exit_code, int) and exit_code != 0) or bool(err_code)
            if is_err:
                error_runs += 1
                cmd_name = str(rec.get("cmd") or rec.get("command") or "unknown")
                failed_cmds[cmd_name] += 1
                if err_code:
                    recent_error_codes.append(str(err_code))

    top_failed = [{"cmd": cmd, "count": cnt} for cmd, cnt in failed_cmds.most_common(3)]
    error_rate = round(error_runs / total_runs, 4) if total_runs > 0 else 0.0
    return {
        "status": "ok",
        "files": [p.name for p in candidates],
        "total_runs": total_runs,
        "error_runs": error_runs,
        "error_rate": error_rate,
        "top_failed_commands": top_failed,
        "recent_error_codes": recent_error_codes[-5:],
    }


def build_blind_judge_prompts(
    skill_dir: Path,
    office_dir: Optional[Path],
    tier1_summary: Dict[str, Any],
    with_reflection: bool = False,
    reflection_only: bool = False,
) -> List[Dict[str, str]]:
    """Sinh 4 Single-Focus Aspect Prompts (+2 Reflection khi bật --with-reflection; hoặc chỉ 2 Reflection khi --reflection-only)."""
    office_note = f" và Văn phòng Sống tại `{office_dir}`" if office_dir else ""
    tier1_brief = json.dumps(
        {
            "skill": tier1_summary["skill_report"]["skill"],
            "build_aspects_declared": tier1_summary["skill_report"].get("build_aspects_declared"),
            "build_aspects_detected": tier1_summary["skill_report"].get("build_aspects_detected"),
            "coordination_mode": tier1_summary["skill_report"].get("coordination_mode"),
            "is_aspect3_speak_only": tier1_summary["skill_report"].get("is_aspect3_speak_only", tier1_summary["skill_report"].get("is_aspect2_speak_only")),
        "is_aspect2_speak_only": tier1_summary["skill_report"].get("is_aspect2_speak_only"),
            "skill_errors": tier1_summary["skill_report"]["errors"],
            "skill_warnings": tier1_summary["skill_report"]["warnings"],
            "office_errors": len(tier1_summary["office_report"]["errors"]) if tier1_summary["office_report"] else 0,
            "pytest_status": tier1_summary["pytest_report"]["status"],
            "pytest_summary": str(tier1_summary["pytest_report"].get("summary") or "")[:300],
            "cli_probe_failed": len(tier1_summary["cli_help_probe"]["failed"]),
            "cli_telemetry": tier1_summary["skill_report"].get("cli_telemetry", {}),
            "runtime_telemetry_status": tier1_summary["runtime_telemetry"]["status"],
            "runtime_error_rate": tier1_summary["runtime_telemetry"].get("error_rate"),
            "top_failed_commands": tier1_summary["runtime_telemetry"].get("top_failed_commands", []),
        },
        ensure_ascii=False,
    )
    evidence_rule = (
        "CHỈ soi đúng khía cạnh được giao; KHÔNG tự suy diễn ngoài tệp thực tế. "
        "Mỗi mục trong p0/p1/p2 BẮT BUỘC có `file_path` thật và `evidence_quote` nguyên văn (>= 12 ký tự) trích trực tiếp từ tệp. "
        "Trả về đúng JSON Schema được yêu cầu (aspect, verdict [SHIP_READY|ITERATE_REQUIRED], p0, p1, p2, summary)."
    )
    core_prompts: List[Dict[str, str]] = [
        {
            "judge_id": "aspect_routing_and_contract",
            "aspect": "routing_and_contract",
            "role": "Aspect 1: Routing & Contract",
            "type_name": "code-reviewer",
            "prompt": (
                f"Bạn là Giám khảo Khía cạnh #1 (`routing_and_contract`). Đối tượng: `{skill_dir}`{office_note}. "
                f"Tóm tắt Tầng 1: {tier1_brief}. "
                "Phạm vi DUY NHẤT (Cổng 1, 2, 5, 7): kiểm tra Hai Hợp Đồng (`SKILL.md` <-> `JD.md`), "
                "khai báo `cc.aspects` khớp cấu trúc thực tế trên đĩa (`build_aspects_declared` vs `build_aspects_detected`), "
                "độ chuẩn S.T.N. (`description` hợp lệ PyYAML có đủ vế dương Dùng khi nào lẫn vế âm Không dùng khi nào, "
                "không chứa `when_to_use`, không mã nội bộ, không tự quy chiếu `/self`, không rò hạ tầng, chọn đúng `1/3` chế độ kích hoạt "
                "chống gọi quá mức và ranh giới loại trừ đối xứng hai chiều với các kỹ năng láng giềng), "
                "ngân sách dòng và cấu trúc nạp tiệm tiến, độ sâu `subskills=1`, sạch PII/bí mật/đường dẫn máy cá nhân. "
                + evidence_rule
            ),
        },
        {
            "judge_id": "aspect_5tier_allocation_and_graph",
            "aspect": "5tier_allocation_and_graph",
            "role": "Aspect 2: 5-Tier & Graph/Chain",
            "type_name": "code-reviewer",
            "prompt": (
                f"Bạn là Giám khảo Khía cạnh #2 (`5tier_allocation_and_graph`). Đối tượng: `{skill_dir}`{office_note}. "
                f"Tóm tắt Tầng 1: {tier1_brief}. "
                "Phạm vi DUY NHẤT (Cổng 3 — Ma trận Phân công 5 Cấp: Máy -> Chặn Code -> 1 AI -> Subagent + Graph/Chain -> Người): "
                "(1) Có thao tác lặp/tất định nào đang để AI tự nghĩ hoặc tự viết script tại chỗ thay vì CLI 0-token không? "
                "(2) Có dùng Regex/luật cứng thay LLM phán xét ngữ nghĩa không? "
                "(3) Nếu kỹ năng có >= 4 nguyên tắc đánh giá LLM đồng thời khó chặn bằng code (sáng tạo, thẩm định, giải pháp, slide/content...), "
                "đã chia nhỏ sang Subagent chuyên biệt + Graph/Chain Prompt (invoke_subagent / run_workflow) để chống ảo giác chưa? "
                + evidence_rule
            ),
        },
        {
            "judge_id": "aspect_hard_invariants_and_safety",
            "aspect": "hard_invariants_and_safety",
            "role": "Aspect 3: Hard Invariants & Safety",
            "type_name": "code-reviewer",
            "prompt": (
                f"Bạn là Giám khảo Khía cạnh #3 (`hard_invariants_and_safety`). Đối tượng: `{skill_dir}`{office_note}. "
                f"Tóm tắt Tầng 1: {tier1_brief}. "
                "Phạm vi DUY NHẤT (Cổng 4 — Hard Invariants & Side-Effect Guard): "
                "soi trực tiếp `scripts/` và `JD.md` xem các quy tắc an toàn khi ghi/xóa/di chuyển/gửi ra ngoài đã được khóa cứng bằng code chưa "
                "(`--dry-run`, chặn ghi đè khi thiếu `--force`, `manifest/rollback`, `idempotency`, máy trạng thái, `must_escalate` / Human Gate, circuit breaker). "
                "Phát hiện mọi bất biến chỉ viết bằng văn xuôi mà code không kiểm. "
                + evidence_rule
            ),
        },
        {
            "judge_id": "aspect_evidence_tests_and_runtime",
            "aspect": "evidence_tests_and_runtime",
            "role": "Aspect 4: Evidence, Tests & Runtime",
            "type_name": "code-reviewer",
            "prompt": (
                f"Bạn là Giám khảo Khía cạnh #4 (`evidence_tests_and_runtime`). Đối tượng: `{skill_dir}`{office_note}. "
                f"Tóm tắt Tầng 1: {tier1_brief}. "
                "Phạm vi DUY NHẤT (Cổng 6 & 8): đọc các tệp kiểm thử trong `scripts/tests/` (xác minh 0 mock giả, có Golden Fixture trên `tmp_path`), "
                "kiểm tra kết quả `pytest_report` & `cli_help_probe`, kiểm tra cấu hình `reports/cli_telemetry.jsonl` (nếu là Agent có Văn phòng Sống), "
                "và xác nhận mục `## Gotchas` phản ánh đúng lỗi thực chiến. "
                + evidence_rule
            ),
        },
    ]
    reflection_prompts: List[Dict[str, str]] = [
        {
            "judge_id": "reflection_layers_1_to_4_spine",
            "aspect": "reflection_layers_1_to_4_spine",
            "role": "Aspect 5a: Reflection Layers 1-4 (Spine & Invariants)",
            "type_name": "research",
            "prompt": (
                "Bạn là Giám khảo Phản Tư #5a (`reflection_layers_1_to_4_spine`). Đọc `subskills/skill-reflection/SKILL.md` và "
                "`subskills/skill-reflection/references/01_seven_layer_reflection_framework.md` (trong `.agents/skills/skill/`), "
                f"rồi soi trực tiếp `{skill_dir}`{office_note} cùng Tầng 1 ({tier1_brief}). "
                "Phạm vi DUY NHẤT: phản tư Lớp 1–4 (*Hình dáng kho & SSOT*, *Phân tích tĩnh tầng thực thi*, *Kiểm thử & Sa bàn giả lập*, *Bất biến khóa code*) "
                "và đối chiếu `cc.aspects` (`build_aspects_declared` vs `build_aspects_detected`), "
                "săn các bẫy #1 (ảo giác vỏ sạch), #2 (bất biến bằng văn xuôi), #3 (tự đá bóng tự thổi còi), #5 (thiếu --dry-run/rollback/idempotency). "
                + evidence_rule
            ),
        },
        {
            "judge_id": "reflection_layers_5_to_7_runtime",
            "aspect": "reflection_layers_5_to_7_runtime",
            "role": "Aspect 5b: Reflection Layers 5-7 (Runtime & 5-Tier)",
            "type_name": "research",
            "prompt": (
                "Bạn là Giám khảo Phản Tư #5b (`reflection_layers_5_to_7_runtime`). Đọc `subskills/skill-reflection/SKILL.md` và "
                "`subskills/skill-reflection/references/01_seven_layer_reflection_framework.md` (trong `.agents/skills/skill/`), "
                f"rồi soi trực tiếp `{skill_dir}`{office_note} cùng Tầng 1 ({tier1_brief}). "
                "Phạm vi DUY NHẤT: phản tư Lớp 5–7 (*Quan sát vận hành thực tế & Telemetry*, *Vòng phản hồi nhanh & Lỗi chỉ dẫn sửa*, *Phân công 5 cấp & Tách Subagent*) "
                "theo Khung 7 Cấp Nâng Cấp Phi Tuyến Tính (`cc.aspects`) "
                "và săn các bẫy #4 (để AI tự viết script / lạm dụng Regex / nhồi >= 4 tiêu chí LLM vào 1 prompt), #6 (thiếu sa bàn nhanh), #7 (đánh giá học vẹt). "
                + evidence_rule
            ),
        },
    ]
    if reflection_only:
        return reflection_prompts
    return core_prompts + (reflection_prompts if with_reflection else [])


VALID_ASPECTS = frozenset({
    "routing_and_contract",
    "5tier_allocation_and_graph",
    "hard_invariants_and_safety",
    "evidence_tests_and_runtime",
    "reflection_layers_1_to_4_spine",
    "reflection_layers_5_to_7_runtime",
})
MAX_FIX_ROUNDS = 3
APPROVAL_REF_RE = re.compile(
    r"^(?:PROP-\d{6}-\d{2}|(?:CEO|RM|DEC|APPROVAL)-[A-Z0-9][A-Z0-9_-]{2,})$",
    re.IGNORECASE,
)
_SYSTEM_IMPACT_CODE_PAT = re.compile(
    r"\b(?:write_text|write_bytes|shutil\.move|shutil\.copy|shutil\.rmtree|os\.unlink|os\.remove|os\.rename|"
    r"subprocess\.(?:run|Popen|call|check_output)|sqlite3\.connect|requests\.(?:post|put|delete|patch)|"
    r"urllib\.request|write_file|edit_file|run_command|webhook)\b"
    r"|\.unlink\s*\(|--dry-run|--force|open\([^)]*['\"][wax+][^'\"]*['\"]",
    re.IGNORECASE,
)
_APP_WRAPPER_TYPES = frozenset({"app-wrapper", "live-state", "artifact-engine"})
_LAYER_MIX_SIGNALS = ("giọng văn", "voice fingerprint", "khẩu ngữ", "văn phong", "tâm lý 1-1")


def check_app_wrapper_hygiene(skill_dir: Path) -> Dict[str, Any]:
    """Kiểm tra có điều kiện cho gói App-Wrapper: chống rải phẳng công cụ & cảnh báo trộn tầng (G15)."""
    sm = skill_dir / "SKILL.md"
    if not sm.is_file():
        return {"applicable": False, "wrapper_type": None, "verb_family_count": 0, "warnings": []}

    raw_text = sm.read_text(encoding="utf-8", errors="ignore")
    fm, _, _, _ = lsp.parse_yaml_frontmatter_fields(raw_text)
    meta = lsp._parse_cc_metadata(fm)
    wrapper_type = str(meta.get("cc.wrapper_type") or "").strip().lower()
    is_opt_in = (wrapper_type in _APP_WRAPPER_TYPES) or (
        skill_dir.name != "skill" and "12_app_wrapper_and_plugin_architecture.md" in raw_text
    )
    if not is_opt_in:
        return {"applicable": False, "wrapper_type": None, "verb_family_count": 0, "warnings": []}

    top_level_verbs: set[str] = set()
    arg_hint = ""
    if fm:
        m_hint = re.search(r"(?m)^argument-hint:\s*(.+)$", fm)
        if m_hint:
            arg_hint = m_hint.group(1).strip().strip("'\"")
    for m in re.finditer(r"\[([^\]]+)\]", arg_hint):
        inner = m.group(1)
        if "|" in inner:
            for part in inner.split("|"):
                tok = part.strip()
                if tok and not tok.startswith(("<", "-")):
                    top_level_verbs.add(tok)

    # Ghi nhận thêm danh mục parser để báo cáo thông số, nhưng không phạt số nhóm có phân cấp;
    # chỉ cảnh báo nếu mặt tiền `argument-hint` rải phẳng quá dày (>= 20 lệnh đồng cấp).
    warnings: List[str] = []
    if len(top_level_verbs) >= 20:
        warnings.append(
            f"[App-Wrapper Flat Command Bloat] Mặt tiền argument-hint đang rải phẳng {len(top_level_verbs)} lệnh đồng cấp. "
            "Cân nhắc gom nhóm theo ý định và dùng --help nạp tiệm tiến theo nhu cầu."
        )

    lower_body = raw_text.lower()
    mix_hits = [sig for sig in _LAYER_MIX_SIGNALS if sig in lower_body]
    if mix_hits:
        warnings.append(
            f"[App-Wrapper Layer Mixing] SKILL.md chứa tín hiệu tư duy nghề ({', '.join(mix_hits)}). "
            "Theo Luật G15, tách Tầng 3 sang Cognitive Domain Skill độc lập."
        )

    return {
        "applicable": True,
        "wrapper_type": wrapper_type or "opt-in-ref",
        "verb_family_count": len(top_level_verbs),
        "warnings": warnings,
    }


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _is_within(child: Path, parent: Optional[Path]) -> bool:
    if parent is None:
        return False
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _resolve_evidence_file(
    raw_path: str,
    workspace_root: Path,
    skill_dir: Path,
    office_dir: Optional[Path],
) -> Optional[Path]:
    if not raw_path or not raw_path.strip():
        return None
    cand = Path(raw_path.strip())
    search_list: List[Path] = []
    if cand.is_absolute():
        search_list.append(cand)
    else:
        search_list.extend([workspace_root / cand, skill_dir / cand])
        if office_dir:
            search_list.append(office_dir / cand)
    for item in search_list:
        try:
            if item.is_file():
                resolved = item.resolve()
                if _is_within(resolved, skill_dir) or _is_within(resolved, office_dir):
                    return resolved
        except OSError:
            continue
    return None


def _has_disk_scripts(skill_dir: Path) -> bool:
    """Return True if skill_dir/scripts or non-vendor subskills/*/scripts contains real .py/.sh scripts."""
    cand_dirs: List[Path] = []
    if (skill_dir / "scripts").is_dir():
        cand_dirs.append(skill_dir / "scripts")
    sub_root = skill_dir / "subskills"
    if sub_root.is_dir():
        for sub in sorted(sub_root.iterdir()):
            if not sub.is_dir() or sub.name == "skill-creator" or (sub / "UPSTREAM_VENDOR").is_file():
                continue
            if (sub / "scripts").is_dir():
                cand_dirs.append(sub / "scripts")
    for sdir in cand_dirs:
        for f in sdir.rglob("*"):
            if (
                f.is_file()
                and f.suffix in (".py", ".sh")
                and not any(part in ("__pycache__", ".pytest_cache", "tests") for part in f.parts)
                and not f.name.startswith("test_")
            ):
                return True
    return False


def _fallback_breaker_log_path(skill_dir: Path) -> Path:
    """Return persistent outside-skill fallback telemetry path when office_dir is None."""
    digest = hashlib.sha256(str(skill_dir.resolve()).encode("utf-8")).hexdigest()[:16]
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", skill_dir.name).strip("_") or "skill"
    return Path(tempfile.gettempdir()) / "cc_skill_audit_breaker" / f"{safe_name}_{digest}.jsonl"


def has_system_impact_signals(skill_dir: Path) -> bool:
    """Return True if an Aspect 3-4 skill exhibits write, delete, network, or external side-effect signals."""
    if (skill_dir / "CONNECTORS.md").is_file():
        return True
    skill_md = skill_dir / "SKILL.md"
    if skill_md.is_file():
        sm_body = lsp._strip_gotchas_section(lsp._strip_frontmatter(skill_md.read_text(encoding="utf-8", errors="ignore")))
        if re.search(r"\b(write_file|edit_file|run_command|webhook)\b", sm_body):
            return True
    for folder in ("scripts", "workflows"):
        root = skill_dir / folder
        if not root.is_dir():
            continue
        for py_f in root.rglob("*.py"):
            if any(part in ("__pycache__", ".pytest_cache", "tests") for part in py_f.parts) or py_f.name.startswith("test_"):
                continue
            txt = py_f.read_text(encoding="utf-8", errors="ignore")
            if _SYSTEM_IMPACT_CODE_PAT.search(txt):
                return True
        for sh_f in root.rglob("*.sh"):
            if any(part in ("__pycache__", ".pytest_cache", "tests") for part in sh_f.parts):
                continue
            return True
    return False


def resolve_min_aspects(
    skill_dir: Path,
    office_dir: Optional[Path],
    tier1_report: Optional[Dict[str, Any]] = None,
    with_reflection: bool = False,
    explicit_min_aspects: Optional[int] = None,
) -> int:
    """Resolve minimum required aspects deterministically and prevent downgrading Agent/Reflection floor."""
    t1_skill_rep = tier1_report.get("skill_report") if isinstance(tier1_report, dict) and isinstance(tier1_report.get("skill_report"), dict) else {}
    has_t1_aspects = any(k in t1_skill_rep for k in ("build_aspects_detected", "build_aspects_declared", "is_aspect2_speak_only"))
    if has_t1_aspects:
        skill_rep = t1_skill_rep
    else:
        sl = lsp.SkillLinter(str(skill_dir))
        sl.lint_all(quiet=True)
        skill_rep = sl.to_dict()
    aspects = set(skill_rep.get("build_aspects_detected") or []) | set(skill_rep.get("build_aspects_declared") or [])
    prompts_t1 = tier1_report.get("blind_judge_prompts") if isinstance(tier1_report, dict) else None
    is_reflection_only_t1 = (
        isinstance(prompts_t1, list)
        and len(prompts_t1) == 2
        and all(
            isinstance(p, dict) and str(p.get("judge_id", "")).startswith("reflection_")
            for p in prompts_t1
        )
    )
    has_refl_prompts = isinstance(prompts_t1, list) and (
        len(prompts_t1) >= 6
        or (not is_reflection_only_t1 and any("reflection_" in str(p.get("judge_id", "")) for p in prompts_t1 if isinstance(p, dict)))
    )
    is_agent = (6 in aspects) or (7 in aspects)
    is_agent_or_refl = (not is_reflection_only_t1) and (with_reflection or has_refl_prompts or is_agent)
    is_static_aspect2 = bool(skill_rep.get("is_aspect3_speak_only", skill_rep.get("is_aspect2_speak_only"))) and office_dir is None
    if isinstance(tier1_report, dict) and "has_system_impact_signals" in tier1_report:
        has_sys_impact = bool(tier1_report.get("has_system_impact_signals"))
    else:
        has_sys_impact = has_system_impact_signals(skill_dir)

    if is_agent_or_refl:
        required_floor = 6
    elif is_reflection_only_t1 or is_static_aspect2:
        required_floor = 2
    else:
        required_floor = 4

    if explicit_min_aspects is not None:
        compact_floor = 2 if (is_reflection_only_t1 or (not is_agent and not has_sys_impact and office_dir is None)) else required_floor
        return max(compact_floor, int(explicit_min_aspects))
    return required_floor


def _count_trailing_failed_rounds(
    office_dir: Optional[Path],
    skill_name: str,
    cmd_scope: str = "audit_skill_or_agent",
    skill_dir: Optional[Path] = None,
) -> int:
    """Count trailing consecutive failed runs (exit_code != 0) for skill_name & cmd_scope."""
    if office_dir and office_dir.is_dir():
        main_log = office_dir / "reports" / "cli_telemetry.jsonl"
    elif skill_dir is not None:
        main_log = _fallback_breaker_log_path(skill_dir)
    else:
        return 0
    if not main_log.is_file():
        return 0
    records: List[Dict[str, Any]] = []
    for raw_line in main_log.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(rec, dict) and str(rec.get("skill") or "") == skill_name:
            records.append(rec)
    stop_cmds = {cmd_scope, "audit_skill_or_agent:breaker_reset"}
    trailing = 0
    for rec in reversed(records):
        rec_cmd = str(rec.get("cmd") or rec.get("command") or "")
        exit_code = rec.get("exit_code", 0)
        err_code = str(rec.get("error_code") or "")
        if rec_cmd in stop_cmds and isinstance(exit_code, int) and exit_code == 0:
            break
        if rec_cmd == cmd_scope and isinstance(exit_code, int) and exit_code != 0:
            if err_code == "CIRCUIT_BREAKER_TRIPPED":
                continue
            trailing += 1
    return trailing


def aggregate_and_verify_aspect_verdicts(
    skill_dir: Path,
    office_dir: Optional[Path],
    verdicts: List[Dict[str, Any]],
    min_aspects: Optional[int] = None,
    tier1_report: Optional[Dict[str, Any]] = None,
    fix_round: int = 1,
    reset_breaker: bool = False,
    with_reflection: bool = False,
) -> Dict[str, Any]:
    """Hậu kiểm bằng code Python: xác minh phạm vi + trích dẫn nguyên văn, đối chiếu Tầng 1 và chốt phán quyết."""
    resolved_min_aspects = resolve_min_aspects(
        skill_dir,
        office_dir,
        tier1_report=tier1_report,
        with_reflection=with_reflection,
        explicit_min_aspects=min_aspects,
    )
    workspace_root = next(
        (p for p in [skill_dir, *skill_dir.parents] if (p / ".agents" / "skills").is_dir()),
        skill_dir,
    )
    missing_files: List[Dict[str, Any]] = []
    unverified_quotes: List[Dict[str, Any]] = []
    hallucination_warnings: List[Dict[str, Any]] = []
    file_cache: Dict[Path, str] = {}

    total_p0 = 0
    total_p1 = 0
    total_p2 = 0
    aspect_summaries: List[Dict[str, Any]] = []
    invalid_aspects: List[str] = []

    for idx, v in enumerate(verdicts):
        if not isinstance(v, dict):
            continue
        aspect = str(v.get("aspect") or f"aspect_{idx + 1}")
        if aspect not in VALID_ASPECTS:
            invalid_aspects.append(aspect)
        verdict_val = str(v.get("verdict") or "ITERATE_REQUIRED")
        p0_list = v.get("p0") if isinstance(v.get("p0"), list) else []
        p1_list = v.get("p1") if isinstance(v.get("p1"), list) else []
        p2_list = v.get("p2") if isinstance(v.get("p2"), list) else []
        total_p0 += len(p0_list)
        total_p1 += len(p1_list)
        total_p2 += len(p2_list)

        aspect_summaries.append(
            {
                "aspect": aspect,
                "verdict": verdict_val,
                "p0": len(p0_list),
                "p1": len(p1_list),
                "p2": len(p2_list),
                "summary": str(v.get("summary") or ""),
            }
        )

        for sev, items in (("p0", p0_list), ("p1", p1_list), ("p2", p2_list)):
            for item in items:
                if not isinstance(item, dict):
                    continue
                fp_raw = str(item.get("file_path") or "")
                quote = str(item.get("evidence_quote") or "")
                resolved = _resolve_evidence_file(fp_raw, workspace_root, skill_dir, office_dir)
                if not resolved:
                    rec = {"aspect": aspect, "severity": sev, "file_path": fp_raw, "issue": str(item.get("issue") or "")}
                    missing_files.append(rec)
                    if sev in ("p0", "p1"):
                        hallucination_warnings.append({**rec, "reason": "FILE_NOT_FOUND_OR_OUT_OF_SCOPE"})
                    continue

                if resolved not in file_cache:
                    file_cache[resolved] = _norm_ws(resolved.read_text(encoding="utf-8", errors="ignore"))
                norm_quote = _norm_ws(quote)
                compact_len = len(re.sub(r"\s+", "", quote))
                if not norm_quote or compact_len < 12 or norm_quote not in file_cache[resolved]:
                    reason = (
                        "EMPTY_QUOTE"
                        if not norm_quote
                        else ("QUOTE_TOO_SHORT" if compact_len < 12 else "QUOTE_NOT_FOUND_IN_FILE")
                    )
                    rec = {
                        "aspect": aspect,
                        "severity": sev,
                        "file_path": fp_raw,
                        "evidence_quote": quote[:160],
                        "reason": reason,
                    }
                    unverified_quotes.append(rec)
                    if sev in ("p0", "p1"):
                        hallucination_warnings.append(rec)

    tier1_gate_failures: List[str] = []
    needs_tier1 = resolved_min_aspects >= 4 or office_dir is not None or (skill_dir / "scripts").is_dir()
    if tier1_report is None:
        if needs_tier1:
            tier1_gate_failures.append("TIER1_REPORT_MISSING")
    elif isinstance(tier1_report, dict):
        t1_target = str(tier1_report.get("target_skill") or "").strip()
        if not t1_target:
            tier1_gate_failures.append("TIER1_TARGET_MISSING")
        else:
            try:
                if Path(t1_target).resolve() != skill_dir.resolve():
                    tier1_gate_failures.append(f"TIER1_TARGET_MISMATCH ({t1_target})")
            except OSError:
                tier1_gate_failures.append("TIER1_TARGET_MISMATCH")
        skill_rep_t1 = tier1_report.get("skill_report")
        if not isinstance(skill_rep_t1, dict) or skill_rep_t1.get("strict_v5") is not True:
            tier1_gate_failures.append("TIER1_STRICT_V5_REQUIRED")
        if office_dir is not None:
            t1_office = str(tier1_report.get("target_office") or "").strip()
            if not t1_office:
                tier1_gate_failures.append("TIER1_OFFICE_MISSING")
            else:
                try:
                    if Path(t1_office).resolve() != office_dir.resolve():
                        tier1_gate_failures.append(f"TIER1_OFFICE_MISMATCH ({t1_office})")
                except OSError:
                    tier1_gate_failures.append("TIER1_OFFICE_MISMATCH")
        if tier1_report.get("tier1_verdict") != "PASS":
            tier1_gate_failures.append(f"TIER1_VERDICT_NOT_PASS ({tier1_report.get('tier1_verdict')})")
        total_scripts = (skill_rep_t1 if isinstance(skill_rep_t1, dict) else {}).get("cli_telemetry", {}).get("total_scripts", 0)
        has_scripts = _has_disk_scripts(skill_dir) or (isinstance(total_scripts, int) and total_scripts > 0)
        pytest_status = (tier1_report.get("pytest_report") if isinstance(tier1_report.get("pytest_report"), dict) else {}).get("status")
        if has_scripts and pytest_status != "passed":
            tier1_gate_failures.append(f"TIER1_TESTS_NOT_PASSED_FOR_SCRIPT_SKILL ({pytest_status})")
        cli_probe_status = (tier1_report.get("cli_help_probe") if isinstance(tier1_report.get("cli_help_probe"), dict) else {}).get("status")
        if has_scripts and cli_probe_status == "skipped":
            tier1_gate_failures.append("TIER1_CLI_PROBE_SKIPPED_FOR_SCRIPT_SKILL")
    else:
        tier1_gate_failures.append("TIER1_REPORT_INVALID")

    if reset_breaker:
        trailing_failed_rounds = 0
        effective_fix_round = 1
    else:
        trailing_failed_rounds = _count_trailing_failed_rounds(
            office_dir,
            skill_dir.name,
            cmd_scope="audit_skill_or_agent:verify_verdicts",
            skill_dir=skill_dir,
        )
        effective_fix_round = max(fix_round, trailing_failed_rounds + 1)
    circuit_breaker_triggered = effective_fix_round > MAX_FIX_ROUNDS
    aspect_count = len(aspect_summaries)
    unique_aspects = [a["aspect"] for a in aspect_summaries]
    duplicate_aspects = sorted({name for name in unique_aspects if unique_aspects.count(name) > 1})
    unverified_count = len(missing_files) + len(unverified_quotes)
    all_ship_ready = (
        len(set(unique_aspects)) >= resolved_min_aspects
        and not duplicate_aspects
        and not invalid_aspects
        and all(a["verdict"] == "SHIP_READY" for a in aspect_summaries)
    )
    final_verdict = (
        "SHIP_READY"
        if (
            not circuit_breaker_triggered
            and all_ship_ready
            and total_p0 == 0
            and total_p1 == 0
            and unverified_count == 0
            and not tier1_gate_failures
        )
        else "ITERATE_REQUIRED"
    )
    out_summary: Dict[str, Any] = {
        "final_verdict": final_verdict,
        "fix_round": fix_round,
        "effective_fix_round": effective_fix_round,
        "trailing_failed_rounds": trailing_failed_rounds,
        "max_fix_rounds": MAX_FIX_ROUNDS,
        "circuit_breaker_triggered": circuit_breaker_triggered,
        "min_aspects": resolved_min_aspects,
        "aspect_count": aspect_count,
        "unique_aspect_count": len(set(unique_aspects)),
        "duplicate_aspects": duplicate_aspects,
        "invalid_aspects": sorted(set(invalid_aspects)),
        "tier1_gate_failures": tier1_gate_failures,
        "total_p0": total_p0,
        "total_p1": total_p1,
        "total_p2": total_p2,
        "unverified_count": unverified_count,
        "missing_files": missing_files,
        "unverified_quotes": unverified_quotes,
        "hallucination_warnings": hallucination_warnings,
        "aspects": aspect_summaries,
    }
    if circuit_breaker_triggered:
        out_summary["escalate_to"] = ["maintainer", "owner"]
        out_summary["error_hint"] = (
            f"Circuit breaker triggered (effective_fix_round={effective_fix_round} > MAX_FIX_ROUNDS={MAX_FIX_ROUNDS}). "
            "Stop self-looping, escalate to maintainer and owner, and pass --reset-breaker after approval."
        )
    elif final_verdict != "SHIP_READY":
        out_summary["error_hint"] = (
            "Pass valid --tier1-report matching target_skill with strict_v5=True and pytest passed, "
            "resolve all P0/P1 findings, and verify every file_path + verbatim evidence_quote."
        )
    return out_summary


def run_audit(
    skill_path: Path,
    office_path: Optional[Path],
    strict_v5: bool,
    emit_blind_prompts: bool,
    run_tests: bool = True,
    require_tests: bool = False,
    probe_cli: bool = True,
    with_reflection: bool = False,
    reflection_only: bool = False,
    include_vendor_tests: bool = False,
    fix_round: int = 1,
    reset_breaker: bool = False,
) -> Dict[str, Any]:
    if reset_breaker:
        trailing_failed_rounds = 0
        effective_fix_round = 1
    else:
        trailing_failed_rounds = _count_trailing_failed_rounds(
            office_path,
            skill_path.name,
            cmd_scope="audit_skill_or_agent",
            skill_dir=skill_path,
        )
        effective_fix_round = max(fix_round, trailing_failed_rounds + 1)
    if effective_fix_round > MAX_FIX_ROUNDS:
        cb_msg = (
            f"[Circuit Breaker] Vượt ngưỡng tối đa {MAX_FIX_ROUNDS} lượt sửa liên tiếp "
            f"(effective_fix_round={effective_fix_round}, trailing_failed={trailing_failed_rounds}). "
            "Dừng tự sửa, leo thang lên người bảo trì và chủ sở hữu, sau khi duyệt mới chạy --reset-breaker."
        )
        runtime_telemetry = inspect_runtime_telemetry(office_path)
        res_cb: Dict[str, Any] = {
            "target_skill": str(skill_path),
            "target_office": str(office_path) if office_path else None,
            "strict_v5": strict_v5,
            "tier1_verdict": "FAIL",
            "final_verdict": "ITERATE_REQUIRED",
            "total_errors": 1,
            "total_warnings": 0,
            "skill_report": {
                "skill": skill_path.name,
                "path": str(skill_path),
                "strict_v5": strict_v5,
                "errors": 1,
                "warnings": 0,
                "status": "REJECTED",
                "error_messages": [cb_msg],
                "cli_telemetry": {},
            },
            "subskill_reports": [],
            "office_report": None,
            "pytest_report": {"status": "skipped", "test_files": [], "returncode": None, "summary": "Short-circuited by MAX_FIX_ROUNDS circuit breaker"},
            "cli_help_probe": {"status": "skipped", "probed": [], "passed": [], "failed": []},
            "runtime_telemetry": runtime_telemetry,
            "gate6_errors": [],
            "cli_probe_errors": [],
            "fix_round": fix_round,
            "effective_fix_round": effective_fix_round,
            "trailing_failed_rounds": trailing_failed_rounds,
            "max_fix_rounds": MAX_FIX_ROUNDS,
            "circuit_breaker_triggered": True,
            "escalate_to": ["maintainer", "owner"],
            "error_hint": cb_msg,
        }
        if emit_blind_prompts:
            res_cb["aspect_output_schema"] = ASPECT_OUTPUT_SCHEMA
            res_cb["blind_judge_prompts"] = []
        return res_cb

    sl = lsp.SkillLinter(str(skill_path), strict_v5=strict_v5)
    sl.lint_all(quiet=True)
    skill_rep = sl.to_dict()

    subskill_reports: List[Dict[str, Any]] = []
    sub_root = skill_path / "subskills"
    if sub_root.is_dir():
        for sub_dir in sorted(sub_root.iterdir(), key=lambda p: p.name):
            if not sub_dir.is_dir() or sub_dir.name == "skill-creator" or (sub_dir / "UPSTREAM_VENDOR").is_file():
                continue
            sub_sm = sub_dir / "SKILL.md"
            if not sub_sm.is_file():
                continue
            sub_fm, _, _, _ = lsp.parse_yaml_frontmatter_fields(sub_sm.read_text(encoding="utf-8", errors="ignore"))
            if lsp._parse_cc_metadata(sub_fm).get("cc.vendor_upstream", "").lower() == "true":
                continue
            sub_linter = lsp.SkillLinter(str(sub_dir), strict_v5=strict_v5)
            sub_linter.lint_all(quiet=True)
            subskill_reports.append(sub_linter.to_dict())

    office_rep = check_living_office_v5(office_path, strict_v5=strict_v5) if office_path else None

    gate6_errors: List[str] = []
    if run_tests:
        pytest_report = run_skill_pytest(skill_path, include_vendor_tests=include_vendor_tests)
        if pytest_report["status"] == "failed":
            gate6_errors.append(f"[Cổng 6 Pytest FAIL] {pytest_report['summary']}")
        elif pytest_report["status"] == "missing" and require_tests:
            total_scripts = skill_rep.get("cli_telemetry", {}).get("total_scripts", 0)
            if total_scripts > 0:
                gate6_errors.append("[Cổng 6 Missing Tests] Gói có scripts/*.py nhưng thiếu bộ test_*.py (--require-tests).")
    else:
        pytest_report = {"status": "skipped", "test_files": [], "returncode": None, "summary": "Skipped via --skip-tests or --fast"}

    cli_probe_errors: List[str] = []
    if probe_cli:
        cli_help_probe = probe_cli_help(skill_path)
        for item in cli_help_probe["failed"]:
            cli_probe_errors.append(f"[CLI --help FAIL] {item['script']} (rc={item['returncode']}): {item['error']}")
    else:
        cli_help_probe = {"status": "skipped", "probed": [], "passed": [], "failed": []}

    runtime_telemetry = inspect_runtime_telemetry(office_path)
    app_wrapper_hygiene = check_app_wrapper_hygiene(skill_path)

    subskill_errors = sum(sr.get("errors", 0) for sr in subskill_reports)
    subskill_warnings = sum(sr.get("warnings", 0) for sr in subskill_reports)
    total_errors = (
        skill_rep["errors"]
        + subskill_errors
        + (len(office_rep["errors"]) if office_rep else 0)
        + len(gate6_errors)
        + len(cli_probe_errors)
    )
    total_warnings = (
        skill_rep["warnings"]
        + subskill_warnings
        + (len(office_rep["warnings"]) if office_rep else 0)
        + len(app_wrapper_hygiene["warnings"])
    )

    res: Dict[str, Any] = {
        "target_skill": str(skill_path),
        "target_office": str(office_path) if office_path else None,
        "strict_v5": strict_v5,
        "tier1_verdict": "PASS" if total_errors == 0 else "FAIL",
        "total_errors": total_errors,
        "total_warnings": total_warnings,
        "has_system_impact_signals": has_system_impact_signals(skill_path),
        "app_wrapper_hygiene": app_wrapper_hygiene,
        "skill_report": skill_rep,
        "subskill_reports": subskill_reports,
        "office_report": office_rep,
        "pytest_report": pytest_report,
        "cli_help_probe": cli_help_probe,
        "runtime_telemetry": runtime_telemetry,
        "gate6_errors": gate6_errors,
        "cli_probe_errors": cli_probe_errors,
        "fix_round": fix_round,
        "effective_fix_round": effective_fix_round,
        "trailing_failed_rounds": trailing_failed_rounds,
        "max_fix_rounds": MAX_FIX_ROUNDS,
        "circuit_breaker_triggered": False,
    }
    if emit_blind_prompts:
        res["aspect_output_schema"] = ASPECT_OUTPUT_SCHEMA
        res["blind_judge_prompts"] = build_blind_judge_prompts(
            skill_path,
            office_path,
            res,
            with_reflection=with_reflection,
            reflection_only=reflection_only,
        )
    return res


def append_runtime_telemetry(
    office_dir: Optional[Path],
    skill_name: str,
    cmd: str,
    exit_code: int,
    duration_ms: int,
    error_code: Optional[str] = None,
    error_detail: Optional[str] = None,
    log_path_override: Optional[Path] = None,
) -> Path:
    """Ghi 1 dòng JSONL chuẩn vào reports/cli_telemetry.jsonl tại Văn phòng Sống hoặc bộ đếm dự phòng."""
    if log_path_override is not None:
        log_path = log_path_override
    elif office_dir is not None:
        log_path = office_dir / "reports" / "cli_telemetry.jsonl"
    else:
        raise ValueError("office_dir or log_path_override is required")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "skill": skill_name,
        "cmd": cmd,
        "exit_code": exit_code,
        "duration_ms": duration_ms,
        "dry_run": False,
        "error_code": error_code,
    }
    if error_detail:
        record["error_detail"] = error_detail[:240]
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return log_path


def main() -> int:
    parser = argparse.ArgumentParser(description="v5.0 Skill & Virtual Employee Auditor CLI")
    parser.add_argument("--path", required=True, help="Đường dẫn tới gói Skill")
    parser.add_argument("--office", default=None, help="Đường dẫn tới Văn phòng Sống (nếu là AI Agent)")
    parser.add_argument("--strict-v5", action="store_true", help="Áp ngưỡng nghiêm ngặt v5.0")
    parser.add_argument("--emit-blind-prompts", action="store_true", help="Sinh bộ prompt chấm mù Tầng 2")
    parser.add_argument("--with-reflection", action="store_true", help="Sinh thêm 2 Subagent Phản tư 7 lớp (Lớp 1-4 & Lớp 5-7, tổng 7 cấp nâng cấp)")
    parser.add_argument("--reflection-only", action="store_true", help="Chỉ xuất 2 prompt Phản tư 7 lớp cho chế độ /skill reflect độc lập")
    parser.add_argument("--fast", action="store_true", help="Chế độ nhanh (< 3s): bỏ qua pytest nhưng giữ lint, AST, CLI probe và telemetry")
    parser.add_argument("--deep", action="store_true", help="Chế độ sâu: bật pytest (gồm cả vendor tests) và reflection 4+2")
    parser.add_argument("--include-vendor-tests", action="store_true", help="Bao gồm bộ test của thư viện vendor skill-creator khi chạy pytest")
    parser.add_argument("--skip-tests", action="store_true", help="Bỏ qua chạy pytest tự động trong gói")
    parser.add_argument("--require-tests", action="store_true", help="Bắt buộc gói có scripts/ phải có test_*.py đạt PASS")
    parser.add_argument("--skip-cli-probe", action="store_true", help="Bỏ qua chạy probe --help cho CLI nêu trong SKILL.md")
    parser.add_argument("--log-telemetry", action="store_true", help="Ghi kết quả lượt chạy vào <office>/reports/cli_telemetry.jsonl")
    parser.add_argument("--verify-verdicts", default=None, help="Đường dẫn JSON kết quả các subagent để hậu kiểm bằng chứng & chốt phán quyết")
    parser.add_argument("--tier1-report", default=None, help="Đường dẫn JSON báo cáo Tầng 1 để khóa chéo khi chạy --verify-verdicts")
    parser.add_argument("--min-aspects", type=int, default=None, help="Số khía cạnh tối thiểu cho --verify-verdicts (mặc định tự suy diễn: 6 cho Agent/4+2, 2 cho Aspect 2 tĩnh, 4 cho gói thường)")
    parser.add_argument("--fix-round", type=int, default=1, help=f"Số lượt sửa hiện tại (ngắt mạch khi > {MAX_FIX_ROUNDS})")
    parser.add_argument("--reset-breaker", action="store_true", help="Đặt lại mạch ngắt MAX_FIX_ROUNDS sau khi được người bảo trì hoặc chủ sở hữu duyệt")
    parser.add_argument("--approval-ref", default=None, help="Mã phê duyệt chuẩn (PROP-YYMMDD-NN hoặc OWNER-/MAINTAINER-/DEC-/APPROVAL-*) khi chạy --reset-breaker")
    parser.add_argument("--json", action="store_true", help="Xuất JSON")
    args = parser.parse_args()

    t0 = time.perf_counter()
    skill_dir = Path(args.path).resolve()
    office_dir = Path(args.office).resolve() if args.office else None
    telemetry_override = None if (office_dir and office_dir.is_dir()) else _fallback_breaker_log_path(skill_dir)

    if args.reset_breaker:
        approval_ref = (args.approval_ref or "").strip()
        if not APPROVAL_REF_RE.match(approval_ref):
            err_payload = {
                "error": "BREAKER_RESET_APPROVAL_REQUIRED",
                "error_hint": "Pass --approval-ref matching PROP-YYMMDD-NN or OWNER-/MAINTAINER-/DEC-/APPROVAL-<CODE> to reset the circuit breaker.",
            }
            if args.json:
                print(json.dumps(err_payload, ensure_ascii=False, indent=2))
            else:
                print(f"{err_payload['error']}: {err_payload['error_hint']}", file=sys.stderr)
            return 1
        append_runtime_telemetry(
            office_dir,
            skill_dir.name,
            "audit_skill_or_agent:breaker_reset",
            0,
            0,
            "BREAKER_RESET",
            f"approved_by={approval_ref}",
            log_path_override=telemetry_override,
        )

    if args.verify_verdicts:
        verdict_file = Path(args.verify_verdicts).resolve()
        if not verdict_file.is_file():
            err_payload = {"error": f"Missing verdicts file: {verdict_file}", "error_hint": "Pass valid JSON file path to --verify-verdicts."}
            print(json.dumps(err_payload, ensure_ascii=False, indent=2) if args.json else err_payload["error"], file=sys.stderr)
            return 1
        tier1_obj = None
        if args.tier1_report:
            t1_file = Path(args.tier1_report).resolve()
            if not t1_file.is_file():
                err_payload = {"error": f"Missing tier1 report file: {t1_file}", "error_hint": "Pass valid JSON file path to --tier1-report."}
                print(json.dumps(err_payload, ensure_ascii=False, indent=2) if args.json else err_payload["error"], file=sys.stderr)
                return 1
            tier1_obj = json.loads(t1_file.read_text(encoding="utf-8"))
        raw_obj = json.loads(verdict_file.read_text(encoding="utf-8"))
        verdicts_list = raw_obj.get("verdicts", []) if isinstance(raw_obj, dict) else raw_obj
        summary = aggregate_and_verify_aspect_verdicts(
            skill_dir,
            office_dir,
            verdicts_list if isinstance(verdicts_list, list) else [],
            min_aspects=args.min_aspects,
            tier1_report=tier1_obj,
            fix_round=args.fix_round,
            reset_breaker=args.reset_breaker,
            with_reflection=bool(args.with_reflection or args.deep),
        )
        rc_v = 0 if summary["final_verdict"] == "SHIP_READY" else 1
        should_log_verdicts = bool(args.log_telemetry and office_dir and office_dir.is_dir()) or (office_dir is None)
        if should_log_verdicts:
            elapsed_ms_v = int((time.perf_counter() - t0) * 1000)
            err_detail_v: Optional[str] = None
            if rc_v != 0:
                detail_parts: List[str] = []
                detail_parts.extend(summary.get("tier1_gate_failures", []))
                if summary.get("invalid_aspects"):
                    detail_parts.append("invalid_aspects=" + ",".join(summary["invalid_aspects"]))
                if summary.get("duplicate_aspects"):
                    detail_parts.append("duplicate_aspects=" + ",".join(summary["duplicate_aspects"]))
                detail_parts.append(f"p0={summary.get('total_p0', 0)}")
                detail_parts.append(f"p1={summary.get('total_p1', 0)}")
                detail_parts.append(f"unverified={summary.get('unverified_count', 0)}")
                if summary.get("circuit_breaker_triggered"):
                    detail_parts.append("circuit_breaker_triggered=True (--reset-breaker required)")
                err_detail_v = "; ".join(detail_parts)[:240]
            err_code_v = (
                "CIRCUIT_BREAKER_TRIPPED"
                if summary.get("circuit_breaker_triggered")
                else ("VERIFY_VERDICTS_BLOCKED" if rc_v != 0 else None)
            )
            append_runtime_telemetry(
                office_dir,
                skill_dir.name,
                "audit_skill_or_agent:verify_verdicts",
                rc_v,
                elapsed_ms_v,
                err_code_v,
                err_detail_v,
                log_path_override=telemetry_override,
            )
        if args.json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            print(
                f"verify_verdicts [{summary['final_verdict']}]: aspects={summary['aspect_count']} | "
                f"P0={summary['total_p0']} | P1={summary['total_p1']} | P2={summary['total_p2']} | "
                f"unverified={summary['unverified_count']}"
            )
        return rc_v

    run_tests = True if args.deep else (False if (args.fast or args.skip_tests) else True)
    with_reflection = True if args.deep else args.with_reflection
    include_vendor = True if args.deep else args.include_vendor_tests

    report = run_audit(
        skill_dir,
        office_dir,
        strict_v5=args.strict_v5,
        emit_blind_prompts=args.emit_blind_prompts,
        run_tests=run_tests,
        require_tests=args.require_tests,
        probe_cli=not args.skip_cli_probe,
        with_reflection=with_reflection,
        reflection_only=args.reflection_only,
        include_vendor_tests=include_vendor,
        fix_round=args.fix_round,
        reset_breaker=args.reset_breaker,
    )
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    rc = 0 if (report["tier1_verdict"] == "PASS" and not report.get("circuit_breaker_triggered")) else 1
    should_log_run = bool(args.log_telemetry and office_dir and office_dir.is_dir()) or (office_dir is None and not args.fast)
    if should_log_run:
        err_code = (
            "CIRCUIT_BREAKER_TRIPPED"
            if report.get("circuit_breaker_triggered")
            else ("TIER1_AUDIT_FAIL" if rc != 0 else None)
        )
        sub_errs = [e for sr in report.get("subskill_reports", []) for e in sr.get("error_messages", [])[:1]]
        err_parts = (
            report["skill_report"]["error_messages"][:2]
            + sub_errs[:2]
            + (report["office_report"]["errors"][:2] if report["office_report"] else [])
            + report["gate6_errors"][:2]
            + report["cli_probe_errors"][:2]
        )
        err_detail = " | ".join(err_parts) if rc != 0 and err_parts else (report.get("error_hint") if rc != 0 else None)
        append_runtime_telemetry(
            office_dir,
            skill_dir.name,
            "audit_skill_or_agent",
            rc,
            elapsed_ms,
            err_code,
            err_detail,
            log_path_override=telemetry_override,
        )
        if office_dir and office_dir.is_dir():
            report["runtime_telemetry"] = inspect_runtime_telemetry(office_dir)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(
            f"audit_skill_or_agent [{report['tier1_verdict']}]: skill={skill_dir.name} | "
            f"errors={report['total_errors']} | warnings={report['total_warnings']} | "
            f"pytest={report['pytest_report']['status']} | cli_probe={report['cli_help_probe']['status']}"
        )
        for err in report["skill_report"]["error_messages"]:
            print(f"  [SKILL ERR] {err}")
        for sr in report.get("subskill_reports", []):
            for err in sr.get("error_messages", []):
                print(f"  [SUBSKILL:{sr['skill']} ERR] {err}")
        if report["office_report"]:
            for err in report["office_report"]["errors"]:
                print(f"  [OFFICE ERR] {err}")
        for err in report["gate6_errors"]:
            print(f"  [GATE6 ERR] {err}")
        for err in report["cli_probe_errors"]:
            print(f"  [CLI PROBE ERR] {err}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
