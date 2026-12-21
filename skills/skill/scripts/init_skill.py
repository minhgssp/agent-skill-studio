#!/usr/bin/env python3
"""
Script: init_skill.py
Author: Agent Skill Studio Contributors
Description: Công cụ khởi tạo bộ khung (Scaffold Generator) cho Agent Skill theo chuẩn Búp Bê Nga.
             Tuân thủ triết lý: Script sinh cấu trúc khung, LLM (qua Agy CLI hoặc Agent) điền nội dung nhận thức.
             Tuyệt đối KHÔNG hardcode các câu chữ boilerplate sáo rỗng.

Usage:
    python init_skill.py <skill-name> --domain <domain> [--path <parent-dir>] [--with-llm] [--prompt "<user_intent>"]
"""

import os
import re
import shutil
import sys
import json
import argparse
import importlib.util
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Cấu hình UTF-8 cho Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def _build_stage1_prompt(skill_name: str, domain: str, user_intent: str) -> str:
    """Chặng 1: Soạn mô tả S.T.N., bộ kích hoạt và nguyên tắc cốt lõi."""
    return (
        f"Chặng 1 — Phân tích & Mô tả S.T.N. cho `{skill_name}` (lĩnh vực `{domain}`):\n"
        f"Ý đồ: {user_intent or f'Quy trình chuyên sâu trong lĩnh vực {domain}'}\n"
        "YÊU CẦU (CẤM VĂN MẪU SÁO RỖNG):\n"
        "1. description: chuẩn S.T.N. (`<= 180` ký tự) gồm Làm gì, Dùng khi nào, Không dùng khi nào (không mã nội bộ, không lặp /tên-skill, không dùng when_to_use).\n"
        "2. positive_triggers: 5-7 tình huống thực tế nên kích hoạt.\n"
        "3. negative_triggers: 3-4 tình huống bẫy không kích hoạt.\n"
        "4. constraints: 4-6 nguyên tắc nhân quả cốt lõi (Reason-First).\n"
        "Trả về DUY NHẤT JSON: "
        '{"description": "<= 180 ký tự đủ Làm gì + Dùng khi nào + Không dùng khi nào", '
        '"positive_triggers": ["..."], "negative_triggers": ["..."], "constraints": ["..."]}.'
    )


def _build_stage2_prompt(skill_name: str, domain: str, stage1_json_or_ref: str) -> str:
    """Chặng 2: Sinh quy trình pha, hướng dẫn nghiệp vụ, anti-patterns và khuôn mẫu đầu ra."""
    return (
        f"Chặng 2 — Hướng dẫn & Khuôn mẫu cho `{skill_name}` (lĩnh vực `{domain}`):\n"
        f"Đầu ra Chặng 1: {stage1_json_or_ref}\n"
        "YÊU CẦU:\n"
        "1. phases: 4-5 giai đoạn thực thi tuần tự có objective, actions, deliverables.\n"
        "2. domain_guidelines: 50-100 dòng Markdown chuyên sâu (thuật ngữ, công thức, quy chuẩn ngành).\n"
        "3. anti_patterns: 6-8 lỗi cấm kỵ đặc thù (AP-01..AP-08).\n"
        "4. output_blueprint: Khuôn mẫu Markdown đầu ra chuẩn.\n"
        "Trả về DUY NHẤT JSON: "
        '{"phases": [{"phase_id": 1, "title": "...", "objective": "...", "actions": ["..."], "deliverables": "..."}], '
        '"domain_guidelines": "50-100 dòng Markdown", '
        '"anti_patterns": [{"code": "AP-01", "name": "...", "forbidden_action": "...", "correct_solution": "..."}], '
        '"output_blueprint": "Markdown"}.'
    )


def build_scaffold_prompt(skill_name: str, domain: str, user_intent: str) -> str:
    """Tạo chuỗi Meta-Prompt 2 chặng cho `--prompt-only` (`SCAFFOLD_PROMPT.md`), đồng bộ `call_agy_cli_chain()`."""
    st1 = _build_stage1_prompt(skill_name, domain, user_intent)
    st2 = _build_stage2_prompt(skill_name, domain, "<DÁN_JSON_ĐẦU_RA_CHẶNG_1>")
    return (
        f"# Meta-Prompt Khởi Tạo Năng Lực 2 Chặng: `{skill_name}` (`{domain}`)\n\n"
        "> Thực thi tuần tự Chặng 1 rồi truyền JSON kết quả vào Chặng 2 (đồng bộ chuỗi `call_agy_cli_chain()`).\n\n"
        "## Chặng 1 — Phân Tích S.T.N., Triggers & Constraints\n\n"
        f"{st1}\n\n"
        "---\n\n"
        "## Chặng 2 — Quy Trình Pha, Nghiệp Vụ & Output Blueprint\n\n"
        f"{st2}\n"
    )


def call_agy_cli_for_completion(prompt: str, timeout_sec: int = 45) -> Optional[Dict[str, Any]]:
    """Gửi prompt tới Agy CLI qua stdin để LLM suy luận và trả về JSON có cấu trúc."""
    cmd = [
        "agy",
        "-p", "-",
        "--disable-slash-commands",
        "--output-format", "json",
        "--print-timeout", f"{timeout_sec}s"
    ]
    try:
        proc = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout_sec + 5
        )
        if proc.returncode == 0 and proc.stdout:
            stdout = proc.stdout.strip()
            j_start = stdout.find("{")
            j_end = stdout.rfind("}")
            if j_start != -1 and j_end != -1:
                return json.loads(stdout[j_start:j_end+1])
    except Exception as e:
        print(f"⚠️ Không thể gọi Agy CLI tự động: {e}", file=sys.stderr)
    return None


def _load_rm_agent_provisioner(target_dir: Optional[Path] = None):
    """Tải lớp AgentProvisioner từ registry (không sao chép template văn phòng thủ công)."""
    candidates: List[Path] = [
        Path(__file__).resolve().parents[2] / "rm" / "scripts" / "core_engine" / "agent_provisioner.py",
    ]
    if target_dir is not None:
        for anc in [target_dir, *target_dir.parents]:
            candidates.append(anc / ".agents" / "skills" / "rm" / "scripts" / "core_engine" / "agent_provisioner.py")
            candidates.append(anc / "workspace_hub" / "shared_skills" / "rm" / "scripts" / "core_engine" / "agent_provisioner.py")

    prov_path = next((p for p in candidates if p.is_file()), None)
    if prov_path is None:
        raise FileNotFoundError(
            "Không tìm thấy AgentProvisioner tại .agents/skills/rm/scripts/core_engine/agent_provisioner.py."
        )
    spec = importlib.util.spec_from_file_location("rm_agent_provisioner", str(prov_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Không thể nạp module AgentProvisioner từ {prov_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["rm_agent_provisioner"] = mod
    spec.loader.exec_module(mod)
    return mod.AgentProvisioner


def _provision_living_office_via_rm(
    office_dir: Path,
    skill_name: str,
    domain: str,
    desc: str,
    target_dir: Optional[Path] = None,
    dry_run: bool = True,
    allow_existing: bool = False,
) -> Dict[str, Any]:
    """Ủy quyền khởi tạo Văn phòng Sống qua registry AgentProvisioner (--taskos-pointer)."""
    try:
        AgentProvisioner = _load_rm_agent_provisioner(target_dir)
    except FileNotFoundError:
        resolved_office = office_dir.resolve()
        mission = re.sub(r"\s+", " ", (desc or f"Operate {skill_name} ({domain}).")).strip()[:178]
        role_name = skill_name.replace("-", " ").title()
        agent_id = f"AGENT-{skill_name.upper()}"
        planned = {
            "README.md": f"# {role_name} Office\n\nOffice directory for `{skill_name}` ({domain}).\n",
            "JD.md": (
                f"---\n"
                f"id: {agent_id}\n"
                f"agent_id: {agent_id}\n"
                f"alias: \"@{skill_name}\"\n"
                f"title: \"{role_name}\"\n"
                f"domain: \"{domain}\"\n"
                f"status: active\n"
                f"version: 5.0.0\n"
                f"skills_owned: [\"{skill_name}\"]\n"
                f"---\n\n"
                f"# {role_name} — Job Description (Cấp 6)\n\n"
                f"## 1. Định danh\n"
                f"- **Agent:** `{agent_id}` (`@{skill_name}`)\n"
                f"- **Lĩnh vực:** `{domain}`\n"
                f"- **Kỹ năng sở hữu:** `{skill_name}`\n\n"
                f"## 2. Sứ mệnh và quyền hạn (Cấp 6)\n"
                f"- **Tầm nhìn:** Vận hành bền vững, minh bạch và đo kiểm được trong phạm vi `{domain}`.\n"
                f"- **Sứ mệnh:** {mission}\n"
                f"- **can_decide:** Thực thi đọc dữ liệu, kiểm tra, lập nháp và chạy thử nghiệm `--dry-run` trong phạm vi `{skill_name}`.\n"
                f"- **must_escalate:** Mọi hành động ghi đè sản xuất, xóa dữ liệu, gửi ra ngoài hoặc vượt trần chi phí phải trình chủ sở hữu phê duyệt.\n"
                f"- **Cơ chế xoay xở theo tình huống:** Ưu tiên xử lý tất định trước khi thử phương án dự phòng và khóa **số lần thử tối đa** = `3`.\n\n"
                f"## 3. Công cụ\n"
                f"- Bộ công cụ thuộc gói `skills/{skill_name}/` (ưu tiên script tất định trước khi gọi mô hình).\n\n"
                f"## 4. Phối hợp và bàn giao\n"
                f"- Đọc và cập nhật `handoff.md`, `Memory.md`, `ToDo.md` và `reports/daily/` sau mỗi phiên.\n\n"
                f"## 5. Lằn ranh và nghiệm thu\n"
                f"- **Kiểm chứng kết quả độc lập:** Mọi đầu ra quan trọng phải qua kiểm thử tự động hoặc đánh giá chéo trước khi bàn giao.\n"
                f"- **Cơ chế rút kinh nghiệm:** Ghi bài học lặp lại vào `Memory/lessons_learned.md` sau mỗi sự cố.\n"
                f"- Tuân thủ `0-Delete`, bảo vệ dữ liệu nhạy cảm và kiểm định tự động trước khi bàn giao.\n\n"
                f"<environment_and_paths>\n"
                f"- Skill package: `skills/{skill_name}`\n"
                f"- Office directory: `{resolved_office.name}`\n"
                f"</environment_and_paths>\n\n"
                f"<wakeup_and_schedule>\n"
                f"- Mode: on-demand\n"
                f"</wakeup_and_schedule>\n"
            ),
            "Memory.md": f"# Memory — {role_name}\n\n- Domain: {domain}\n- Notes: See `Memory/lessons_learned.md`.\n",
            "ToDo.md": f"# ToDo — {role_name}\n\n- Pointer: Configure task registry or local checklist here.\n",
            "handoff.md": f"# Handoff — {role_name}\n\n- Status: initialized\n",
            "Changelog.md": f"# Changelog — {role_name}\n\n## [5.0.0]\n- Initialized standalone office.\n",
            "Memory/lessons_learned.md": f"# Lessons Learned — {role_name}\n\n- (Empty on initialization)\n",
        }
        created: List[str] = []
        if not dry_run:
            resolved_office.mkdir(parents=True, exist_ok=True)
            (resolved_office / "reports" / "daily").mkdir(parents=True, exist_ok=True)
            for fname, body in planned.items():
                fp = resolved_office / fname
                fp.parent.mkdir(parents=True, exist_ok=True)
                if allow_existing or not fp.exists():
                    fp.write_text(body, encoding="utf-8", newline="\n")
                created.append(str(fp))
            created.append(str(resolved_office / "reports" / "daily"))
        else:
            created = [str(resolved_office / k) for k in planned] + [str(resolved_office / "reports" / "daily")]
        return {"planned_files": created, "created_files": created, "dry_run": dry_run, "mode": "standalone"}
    resolved_office = office_dir.resolve()
    ws_root = next(
        (
            p
            for p in [resolved_office, *resolved_office.parents]
            if (p / "workspace_ops" / "offices").is_dir()
            and resolved_office.is_relative_to((p / "workspace_ops" / "offices").resolve())
        ),
        None,
    )
    if ws_root is not None:
        offices_root = ws_root / "workspace_ops" / "offices"
        workspace_root = ws_root
    else:
        workspace_root = resolved_office.parent
        offices_root = resolved_office.parent

    mission = re.sub(r"\s+", " ", (desc or f"Vận hành kỹ năng {skill_name} ({domain}).")).strip()[:178]
    agent_id = f"AGENT-{skill_name.upper()}"
    role_name = skill_name.replace("-", " ").title()
    provisioner = AgentProvisioner(offices_root, workspace_root=workspace_root)
    return provisioner.provision_agent(
        agent_id=agent_id,
        slug=skill_name,
        role_name=role_name,
        mission=mission,
        is_subagent=True,
        skill_slug=skill_name,
        dry_run=dry_run,
        confirm=not dry_run,
        office_dir=resolved_office,
        taskos_pointer=True,
        version="5.0.0",
        allow_existing=allow_existing,
    )


def _scaffold_living_office(
    office_dir: Path,
    skill_name: str,
    domain: str,
    desc: str,
    rel_skill_to_root: str = "",
    target_dir: Optional[Path] = None,
    allow_existing: bool = False,
) -> List[str]:
    """Khởi tạo hồ sơ Văn phòng Sống chuẩn v5.0 qua registry AgentProvisioner (--taskos-pointer)."""
    res = _provision_living_office_via_rm(
        office_dir=office_dir,
        skill_name=skill_name,
        domain=domain,
        desc=desc,
        target_dir=target_dir,
        dry_run=False,
        allow_existing=allow_existing,
    )
    resolved_office = office_dir.resolve()
    rel_files: List[str] = []
    for p_str in res.get("created_files", []):
        try:
            rel_files.append(Path(p_str).resolve().relative_to(resolved_office).as_posix())
        except ValueError:
            rel_files.append(p_str)
    return rel_files


OFFICIAL_AGENT_SKILLS_GUARD = frozenset({
    "planner", "auditor", "strategy", "architecture", "media", "social",
    "fac-game-studio", "fac-knowledge", "fac-knowledge-curator", "fac-meeting",
    "audio", "offer", "writing", "messaging", "builder", "workspace",
    "devops", "edu-audit", "edu-orchestrator", "edu-writing", "registry", "assistant",
    "skill", "solution", "topomkt",
})


def call_agy_cli_chain(skill_name: str, domain: str, user_intent: str) -> Optional[Dict[str, Any]]:
    """[Antigravity Native] Tách --with-llm thành chuỗi 2 chặng sạch ngữ cảnh chống nhồi prompt."""
    stage1_prompt = _build_stage1_prompt(skill_name, domain, user_intent)
    st1 = call_agy_cli_for_completion(stage1_prompt)
    if not isinstance(st1, dict) or not isinstance(st1.get("description"), str) or not st1["description"].strip():
        return None
    if len(st1["description"].strip()) > 180:
        return None
    stage2_prompt = _build_stage2_prompt(skill_name, domain, json.dumps(st1, ensure_ascii=False))
    st2 = call_agy_cli_for_completion(stage2_prompt)
    if not isinstance(st2, dict):
        return None
    return {**st1, **st2}


def _has_disk_scripts(target_dir: Path) -> bool:
    scr_dir = target_dir / "scripts"
    if not scr_dir.is_dir():
        return False
    for f in scr_dir.rglob("*"):
        if (
            f.is_file()
            and f.suffix in (".py", ".sh")
            and not any(part in ("__pycache__", ".pytest_cache", "tests") for part in f.parts)
            and not f.name.startswith("test_")
        ):
            return True
    return False


def _validate_verified_report(
    report_path: str,
    skill_name: str,
    target_dir: Path,
    office_dir: Optional[Path] = None,
    office_exists_nonempty: bool = False,
) -> Tuple[bool, str]:
    """Xác thực báo cáo kiểm định độc lập (chặn --fast bỏ pytest và bắt buộc khớp danh tính đích + Văn phòng Sống)."""
    rp = Path(report_path).resolve()
    if not rp.is_file():
        return False, f"Không tìm thấy báo cáo kiểm định: {rp}"
    try:
        data = json.loads(rp.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, f"Báo cáo kiểm định không phải JSON hợp lệ: {exc}"
    if not isinstance(data, dict):
        return False, "Báo cáo kiểm định phải là JSON object."
    if data.get("tier1_verdict") != "PASS":
        return False, f"Báo cáo kiểm định bắt buộc có tier1_verdict == 'PASS' (nhận được '{data.get('tier1_verdict')}')."
    skill_rep = data.get("skill_report") if isinstance(data.get("skill_report"), dict) else {}
    has_strict_v5 = data.get("strict_v5") is True or skill_rep.get("strict_v5") is True
    if not has_strict_v5:
        return False, "Báo cáo kiểm định bắt buộc xác nhận strict_v5 == True (data.strict_v5 hoặc skill_report.strict_v5)."
    is_workflow_ship = data.get("overall_verdict") == "SHIP_READY"
    is_verify_ship = data.get("final_verdict") == "SHIP_READY"
    if not (is_workflow_ship or is_verify_ship):
        return False, "Báo cáo kiểm định bắt buộc đạt overall_verdict/final_verdict == 'SHIP_READY'."
    t2 = data.get("tier2_verified")
    if isinstance(t2, dict):
        if t2.get("final_verdict") != "SHIP_READY" or (t2.get("tier1_gate_failures") or []):
            return False, "Báo cáo SHIP_READY nhưng tier2_verified chưa đạt SHIP_READY hoặc còn tier1_gate_failures."
    elif is_verify_ship:
        if (data.get("tier1_gate_failures") or []) != []:
            return False, "Báo cáo verify-verdicts vẫn còn tier1_gate_failures."
        aspect_count = data.get("aspect_count")
        min_aspects = data.get("min_aspects")
        if not isinstance(aspect_count, int) or not isinstance(min_aspects, int) or aspect_count < min_aspects:
            return False, "Báo cáo verify-verdicts thiếu aspect_count >= min_aspects."
    else:
        return False, "Báo cáo overall_verdict=SHIP_READY bắt buộc kèm tier2_verified đạt SHIP_READY."
    total_scripts = skill_rep.get("cli_telemetry", {}).get("total_scripts", 0)
    has_scripts = _has_disk_scripts(target_dir) or (isinstance(total_scripts, int) and total_scripts > 0)
    pytest_rep = data.get("pytest_report") if isinstance(data.get("pytest_report"), dict) else {}
    pytest_status = pytest_rep.get("status")
    if pytest_status in ("skipped", "failed"):
        return False, f"Từ chối báo cáo --fast/bỏ qua hoặc lỗi pytest ({pytest_status})."
    if has_scripts and pytest_status != "passed":
        return False, f"Từ chối báo cáo chưa đạt pytest passed ({pytest_status}) cho gói có scripts/."
    rep_target = str(data.get("target_skill") or data.get("path") or data.get("skill_path") or "").strip()
    rep_name = str(data.get("skill") or data.get("skill_name") or "").strip()
    if not rep_target and not rep_name:
        return False, "Báo cáo kiểm định thiếu trường nhận diện đích (target_skill/path/skill)."
    if rep_target:
        try:
            if Path(rep_target).resolve() != target_dir.resolve():
                return False, f"Đường dẫn báo cáo ({rep_target}) không khớp đích '{target_dir}'."
        except OSError:
            return False, "Đường dẫn target trong báo cáo kiểm định không hợp lệ."
    elif rep_name != skill_name:
        return False, f"Báo cáo kiểm định dành cho '{rep_name}', không phải '{skill_name}'."
    if office_exists_nonempty and office_dir is not None:
        rep_office = str(data.get("target_office") or data.get("office_path") or "").strip()
        if not rep_office:
            return False, "Báo cáo kiểm định thiếu target_office/office_path cho gói Agent có Văn phòng Sống."
        try:
            if Path(rep_office).resolve() != office_dir.resolve():
                return False, f"Đường dẫn Văn phòng trong báo cáo ({rep_office}) không khớp '{office_dir}'."
        except OSError:
            return False, "Đường dẫn Văn phòng trong báo cáo kiểm định không hợp lệ."
        office_rep = data.get("office_report")
        if isinstance(office_rep, dict) and len(office_rep.get("errors") or []) > 0:
            return False, "Báo cáo Văn phòng Sống (office_report) vẫn còn lỗi chưa khắc phục."
    return True, "OK"


def _resolve_backup_root(target: Path, custom_backup_dir: Optional[str] = None) -> Path:
    """Chọn thư mục sao lưu an toàn ngoài .agents/skills/ và workspace_ops/ (không làm bẩn Archive/Quarantine khi chạy test)."""
    if custom_backup_dir:
        return Path(custom_backup_dir).resolve()
    ws_root = next(
        (
            p
            for p in target.parents
            if ((p / ".agents" / "skills").is_dir() or (p / "workspace_hub" / "shared_skills").is_dir())
            and (p / "workspace_ops").is_dir()
        ),
        None,
    )
    if ws_root is not None:
        skills_root = ws_root / ".agents" / "skills"
        vault_root = ws_root / "workspace_hub" / "shared_skills"
        ops_root = ws_root / "workspace_ops"
        if skills_root in target.parents or vault_root in target.parents or ops_root in target.parents:
            return ws_root / "Archive" / "Quarantine" / "skill_init_backups"
    # Dự phòng nếu chỉ có .agents/skills hoặc workspace_hub/shared_skills trong workspace cục bộ (ví dụ sa bàn tmp_path)
    ws_skills_only = next(
        (p for p in target.parents if (p / ".agents" / "skills").is_dir() or (p / "workspace_hub" / "shared_skills").is_dir()),
        None,
    )
    if ws_skills_only is not None and (
        (ws_skills_only / ".agents" / "skills") in target.parents
        or (ws_skills_only / "workspace_hub" / "shared_skills") in target.parents
    ):
        return ws_skills_only / "Archive" / "Quarantine" / "skill_init_backups"
    return target.parent / "_skill_init_backups"


def _backup_existing_dir(target: Path, custom_backup_dir: Optional[str] = None) -> Path:
    """Di dời thư mục cũ sang vùng cách ly kèm manifest.json action='move' (hỗ trợ rollback an toàn)."""
    backup_root = _resolve_backup_root(target, custom_backup_dir)
    ts_tag = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    entry_dir = backup_root / f"{target.name}_{ts_tag}"
    snapshot_dir = entry_dir / target.name
    entry_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(target), str(snapshot_dir))
    manifest = {
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "reason": "init_skill.py --force pre-overwrite move backup (0-Delete)",
        "operations": [{"action": "move", "src": str(target), "dst": str(snapshot_dir)}],
    }
    (entry_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return entry_dir


DEFAULT_ASPECTS_BY_TYPE: Dict[str, str] = {
    "skill": "3",
    "workflow": "3,4,5",
    "agent": "2,3,4,6",
}
VALID_ASPECT_TOKENS = frozenset({"1", "2", "3", "4", "5", "6", "7", "7A", "7B"})


def _validate_and_normalize_aspects(raw_aspects: Optional[str], skill_type: str) -> Tuple[Optional[str], Optional[str]]:
    """Kiểm tra tính hợp lệ của --aspects trước khi ghi đĩa (fail-fast)."""
    raw_val = raw_aspects if raw_aspects is not None else DEFAULT_ASPECTS_BY_TYPE.get(skill_type, "3")
    if not isinstance(raw_val, str) or not raw_val.strip():
        return None, "Giá trị --aspects không được rỗng (chỉ chấp nhận 1..7, 7A, 7B)."
    tokens = [t.strip() for t in re.split(r"[\s,]+", raw_val.strip()) if t.strip()]
    if not tokens:
        return None, "Giá trị --aspects không được rỗng (chỉ chấp nhận 1..7, 7A, 7B)."
    norm_tokens: List[str] = []
    seen_upper: set[str] = set()
    for tok in tokens:
        up = tok.upper()
        if up not in VALID_ASPECT_TOKENS:
            return None, f"Mã khía cạnh không hợp lệ '{tok}' trong --aspects (chỉ chấp nhận 1..7, 7A, 7B)."
        if up not in seen_upper:
            seen_upper.add(up)
            norm_tokens.append(up)
    if "7A" in seen_upper and "7B" in seen_upper:
        return None, "Không thể đồng thời khai báo cả 7A và 7B trong --aspects."
    if "7" in seen_upper and ("7A" in seen_upper or "7B" in seen_upper):
        coord_mode = "7A" if "7A" in seen_upper else "7B"
        return None, f"Không khai báo đồng thời '7' cùng với '{coord_mode}' trong --aspects (chỉ chọn '7A' hoặc '7B')."
    if "7B" in seen_upper and "6" not in seen_upper:
        return None, "Phối hợp phòng ban '7B' (Swarm) bắt buộc phải đi kèm Cấp '6' trong --aspects."
    if skill_type == "agent" and "6" not in seen_upper:
        return None, "Gói --type agent bắt buộc phải chứa Cấp '6' trong --aspects."
    if skill_type == "workflow" and "5" not in seen_upper:
        return None, "Gói --type workflow bắt buộc phải chứa Cấp '5' trong --aspects."
    if skill_type == "workflow" and "6" in seen_upper:
        return None, "Gói --type workflow không được phép khai báo Cấp '6' trong --aspects (chỉ dành cho --type agent)."
    return ",".join(norm_tokens), None


def init_skill(
    skill_name: str,
    domain: str = "general",
    parent_path: str = ".",
    user_intent: str = "",
    with_llm: bool = False,
    prompt_only: bool = False,
    plugin: bool = False,
    dry_run: bool = False,
    force: bool = False,
    as_json: bool = False,
    skill_type: str = "skill",
    office_path: Optional[str] = None,
    backup_dir: Optional[str] = None,
    verified_report: Optional[str] = None,
    aspects: Optional[str] = None,
) -> Path:
    """Tạo bộ khung cấu trúc v5.0 (có --type agent|skill|workflow, --aspects, --dry-run, chặn path traversal & khóa silent fallback)."""
    aspects_str, aspects_err = _validate_and_normalize_aspects(aspects, skill_type)
    if aspects_err or aspects_str is None:
        if as_json:
            print(json.dumps({"status": "error", "error": aspects_err, "error_hint": "Pass valid --aspects from {1..7,7A,7B} matching --type."}, ensure_ascii=False, indent=2))
        else:
            print(f"❌ {aspects_err}", file=sys.stderr)
        raise SystemExit(1)
    if not re.match(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$", skill_name):
        msg = f"Tên skill không hợp lệ (chỉ cho phép a-z, A-Z, 0-9, '-', '_', không chứa đường dẫn): '{skill_name}'."
        if as_json:
            print(json.dumps({"status": "error", "error": msg, "error_hint": "Use kebab-case name without slashes or '..'."}, ensure_ascii=False, indent=2))
        else:
            print(f"❌ {msg}", file=sys.stderr)
        raise SystemExit(1)

    parent_resolved = Path(parent_path).resolve()
    target_dir = (parent_resolved / skill_name).resolve()
    if target_dir.parent != parent_resolved:
        raise SystemExit(1)

    office_dir: Optional[Path] = None
    if skill_type == "agent":
        if office_path:
            office_dir = Path(office_path).resolve()
        else:
            ws_for_office = next(
                (
                    p
                    for p in [parent_resolved, *parent_resolved.parents]
                    if (p / ".agents" / "skills").resolve() == parent_resolved
                    or (p / ".agents" / "skills") in parent_resolved.parents
                ),
                None,
            )
            if ws_for_office is not None:
                camel_name = "".join(part.capitalize() for part in re.split(r"[-_]+", skill_name) if part) or skill_name.capitalize()
                office_dir = (ws_for_office / "workspace_ops" / "offices" / f"Agent_{camel_name}").resolve()
            else:
                office_dir = (parent_resolved / f"{skill_name}_office").resolve()

    exists_nonempty = target_dir.exists() and any(target_dir.iterdir())
    office_exists_nonempty = bool(office_dir and office_dir.exists() and any(office_dir.iterdir()))
    if (exists_nonempty or office_exists_nonempty) and not force and not dry_run:
        conflict_target = office_dir if office_exists_nonempty and not exists_nonempty else target_dir
        msg = f"Thư mục đích đã tồn tại và không rỗng: {conflict_target}. Truyền --force để ghi đè hoặc dùng --dry-run."
        if as_json:
            print(json.dumps({"status": "error", "target_dir": str(target_dir), "office_dir": str(office_dir) if office_dir else None, "error": msg, "error_hint": "Add --force or choose a new skill/office path."}, ensure_ascii=False, indent=2))
        else:
            print(f"❌ {msg}", file=sys.stderr)
        raise SystemExit(1)

    ws_skills_parent = next((p for p in target_dir.parents if (p / ".agents" / "skills").is_dir()), None)
    ws_vault_parent = next((p for p in target_dir.parents if (p / "workspace_hub" / "shared_skills").is_dir()), None)
    in_prod_skills = bool(ws_skills_parent is not None and (ws_skills_parent / ".agents" / "skills") in target_dir.parents)
    in_prod_vault = bool(ws_vault_parent is not None and (ws_vault_parent / "workspace_hub" / "shared_skills") in target_dir.parents)
    office_ops_parent = next((p for p in office_dir.parents if (p / "workspace_ops" / "offices").is_dir()), None) if office_dir else None
    is_core_prod_overwrite = (
        (exists_nonempty or office_exists_nonempty)
        and force
        and not dry_run
        and (
            (exists_nonempty and (in_prod_skills or in_prod_vault))
            or (office_ops_parent is not None and office_exists_nonempty)
        )
    )
    if is_core_prod_overwrite:
        if not verified_report:
            msg = f"Từ chối ghi đè kỹ năng sản xuất cốt lõi '{skill_name}' khi thiếu --verified-report đạt chuẩn."
            if as_json:
                print(json.dumps({"status": "error", "skill_name": skill_name, "error": msg, "error_hint": "Run audit_skill_or_agent.py --strict-v5 --json and pass --verified-report <report.json>."}, ensure_ascii=False, indent=2))
            else:
                print(f"❌ {msg}", file=sys.stderr)
            raise SystemExit(1)
        ok_rep, rep_msg = _validate_verified_report(
            verified_report,
            skill_name,
            target_dir,
            office_dir=office_dir,
            office_exists_nonempty=office_exists_nonempty,
        )
        if not ok_rep:
            if as_json:
                print(json.dumps({"status": "error", "skill_name": skill_name, "error": rep_msg, "error_hint": "Provide a valid PASS/SHIP_READY JSON report matching the target skill."}, ensure_ascii=False, indent=2))
            else:
                print(f"❌ {rep_msg}", file=sys.stderr)
            raise SystemExit(1)

    aspect_tokens = set(aspects_str.split(","))
    skill_slug = re.sub(r"[^a-z0-9]+", "_", skill_name.lower()).strip("_") or "skill"
    cli_rel_path = f"scripts/{skill_slug}_cli.py"
    planned_files = [
        "SKILL.md",
        "references/01_domain_guidelines.md",
        "references/02_anti_patterns_checklist.md",
        "templates/output_template.md",
        "scripts/README.md",
        "evals/README.md",
    ]
    if "4" in aspect_tokens:
        planned_files.append(cli_rel_path)
    if skill_type == "workflow":
        planned_files.append("workflows/README.md")
    if prompt_only:
        planned_files = ["SCAFFOLD_PROMPT.md"]
    elif plugin:
        planned_files.extend(["CONNECTORS.md", ".claude-plugin/plugin.json"])
    planned_office_files: List[str] = []
    if skill_type == "agent" and not prompt_only and office_dir is not None:
        if dry_run:
            dry_desc = user_intent or f"Kỹ năng {skill_name.replace('-', ' ')} trong lĩnh vực {domain}."
            prov_dry = _provision_living_office_via_rm(
                office_dir=office_dir,
                skill_name=skill_name,
                domain=domain,
                desc=dry_desc,
                target_dir=target_dir,
                dry_run=True,
                allow_existing=True,
            )
            resolved_off = office_dir.resolve()
            for p_str in prov_dry.get("planned_files", []):
                try:
                    planned_office_files.append(Path(p_str).resolve().relative_to(resolved_off).as_posix())
                except ValueError:
                    planned_office_files.append(p_str)
        else:
            planned_office_files = ["README.md", "JD.md", "Memory.md", "ToDo.md", "handoff.md", "Changelog.md", "Memory/lessons_learned.md", "reports/daily/"]

    if dry_run:
        payload = {
            "status": "dry-run",
            "skill_type": skill_type,
            "cc_aspects": aspects_str,
            "skill_name": skill_name,
            "target_dir": str(target_dir),
            "office_dir": str(office_dir) if office_dir else None,
            "exists_nonempty": exists_nonempty,
            "would_overwrite": (exists_nonempty or office_exists_nonempty) and force,
            "planned_files": planned_files,
            "planned_office_files": planned_office_files,
        }
        if as_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"[DRY-RUN] Dự kiến tạo {len(planned_files)} tệp tại {target_dir}: {', '.join(planned_files)}")
            if planned_office_files:
                print(f"[DRY-RUN] Dự kiến tạo {len(planned_office_files)} hồ sơ Văn phòng tại {office_dir}: {', '.join(planned_office_files)}")
        return target_dir

    # Chuẩn bị prompt và gọi LLM TRƯỚC mọi thao tác ghi đĩa (fail-fast, cấm silent fallback)
    prompt = build_scaffold_prompt(skill_name, domain, user_intent)
    llm_data = None
    if with_llm and not prompt_only:
        print("🤖 Đang kích hoạt chuỗi 2 chặng Agy CLI để LLM tôi luyện nội dung nhận thức...", file=sys.stderr)
        llm_data = call_agy_cli_chain(skill_name, domain, user_intent)
        valid_llm = (
            isinstance(llm_data, dict)
            and isinstance(llm_data.get("description"), str)
            and bool(llm_data["description"].strip())
        )
        if not valid_llm:
            err_msg = "Agy CLI thất bại hoặc trả JSON không đúng schema kỳ vọng (đã khóa silent fallback sang Skeleton)."
            if as_json:
                print(json.dumps({"status": "error", "error": err_msg, "error_hint": "Remove --with-llm for offline scaffold or use --prompt-only."}, ensure_ascii=False, indent=2))
            else:
                print(f"❌ {err_msg}", file=sys.stderr)
            raise SystemExit(2)
        print("   ✅ Agy CLI đã phản hồi JSON nhận thức hợp lệ!", file=sys.stderr)

    skill_backup_entry: Optional[Path] = None
    office_backup_entry: Optional[Path] = None
    if exists_nonempty and force and not prompt_only:
        skill_backup_entry = _backup_existing_dir(target_dir, backup_dir)
    if office_dir and office_exists_nonempty and force and not prompt_only:
        office_backup_entry = _backup_existing_dir(office_dir, backup_dir)

    if not as_json:
        print(f"\n{'='*70}")
        print(f"🏗️ KHỞI TẠO BỘ KHUNG NĂNG LỰC ({skill_type.upper()}): {skill_name}")
        print(f"📍 Thư mục đích: {target_dir}")
        if office_dir and not prompt_only:
            print(f"🏢 Văn phòng Sống: {office_dir}")
        print(f"🏷️ Lĩnh vực: {domain}")
        print(f"{'='*70}\n")

    # Tạo các thư mục con theo chuẩn Progressive Disclosure
    target_dir.mkdir(parents=True, exist_ok=True)
    (target_dir / "references").mkdir(exist_ok=True)
    (target_dir / "templates").mkdir(exist_ok=True)
    (target_dir / "scripts").mkdir(exist_ok=True)
    if not prompt_only:
        (target_dir / "evals").mkdir(exist_ok=True)
    if skill_type == "workflow" and not prompt_only:
        (target_dir / "workflows").mkdir(exist_ok=True)

    # 1. Nếu yêu cầu xuất Meta-Prompt
    if prompt_only:
        prompt_file = target_dir / "SCAFFOLD_PROMPT.md"
        prompt_backup_entry: Optional[Path] = None
        if force and prompt_file.exists():
            bak_root = _resolve_backup_root(target_dir, backup_dir)
            ts_tag = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            prompt_backup_entry = bak_root / f"{target_dir.name}_prompt_{ts_tag}"
            prompt_backup_entry.mkdir(parents=True, exist_ok=True)
            dst_prompt = prompt_backup_entry / prompt_file.name
            shutil.move(str(prompt_file), str(dst_prompt))
            mf_payload = {
                "policy": "0-Delete",
                "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                "reason": "init_skill.py --prompt-only --force pre-overwrite 0-Delete backup",
                "operations": [{"action": "move", "src": str(prompt_file), "dst": str(dst_prompt)}],
            }
            (prompt_backup_entry / "manifest.json").write_text(
                json.dumps(mf_payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        prompt_file.write_text(prompt, encoding="utf-8")
        if as_json:
            print(json.dumps({
                "status": "prompt_only",
                "skill_name": skill_name,
                "target_dir": str(target_dir),
                "prompt_file": str(prompt_file),
                "backup_path": str(prompt_backup_entry) if prompt_backup_entry else None,
            }, ensure_ascii=False, indent=2))
        else:
            print(f"📝 Đã xuất bản Meta-Prompt tại: {prompt_file.name}")
            print("   Hãy nạp prompt này cho LLM/Subagent để sinh nội dung chuyên sâu.")
        return target_dir

    # 3. Chuẩn bị nội dung tệp tin
    if llm_data:
        desc = llm_data.get("description", f"Năng lực {skill_name}.")
        pos_triggers = llm_data.get("positive_triggers", [f"yêu cầu {skill_name}"])
        neg_triggers = llm_data.get("negative_triggers", ["các yêu cầu không liên quan"])
        phases = llm_data.get("phases", [])
        constraints = llm_data.get("constraints", [])
        guidelines_md = llm_data.get("domain_guidelines", f"# Hướng dẫn {skill_name}")
        anti_patterns = llm_data.get("anti_patterns", [])
        output_template_md = llm_data.get("output_blueprint", f"# Báo cáo {skill_name}")
    else:
        desc = f"Kỹ năng {skill_name.replace('-', ' ')} trong lĩnh vực {domain}. Dùng khi thực thi tác vụ {domain}. Không dùng cho hỏi đáp chung."
        pos_triggers = [f"khi cần thực thi {skill_name.replace('-', ' ')}", f"tự động hóa {skill_name.replace('-', ' ')}"]
        neg_triggers = ["khi người dùng chỉ hỏi đáp thông thường không liên quan đến quy trình này"]
        phases = [
            {"phase_id": 1, "title": "Tiếp Nhận & Xác Thực Đầu Vào", "objective": "Xác minh tính hợp lệ của hồ sơ dữ liệu.", "actions": ["Kiểm tra tệp tin đầu vào"]},
            {"phase_id": 2, "title": "Phân Tích Ngữ Cảnh Chuyên Môn", "objective": "Đối chiếu với các quy chuẩn ngành.", "actions": ["Tra cứu references/01_domain_guidelines.md"]},
            {"phase_id": 3, "title": "Thực Thi Tác Vụ Cốt Lõi", "objective": "Xử lý nghiệp vụ chuyên sâu.", "actions": ["Áp dụng thuật toán chuyên ngành"]},
            {"phase_id": 4, "title": "Kiểm Định & Tự Sửa Lỗi", "objective": "Rà soát checklist chống sai sót.", "actions": ["Đối chiếu với references/02_anti_patterns_checklist.md"]},
            {"phase_id": 5, "title": "Đóng Gói & Bàn Giao", "objective": "Xuất bản báo cáo theo khuôn mẫu.", "actions": ["Lập biên bản bàn giao theo templates/output_template.md"]}
        ]
        constraints = [
            f"Tuân thủ nghiêm ngặt các quy chuẩn kỹ thuật của lĩnh vực {domain}.",
            "Bảo đảm tính toàn vẹn dữ liệu, tuyệt đối không bịa đặt số liệu (Zero Hallucination)."
        ]
        guidelines_md = f"""# Hướng Dẫn Nghiệp Vụ Chuyên Sâu: {skill_name.replace('-', ' ').title()}

> **Lĩnh vực:** `{domain}` | **Trạng thái:** Khung Skeleton (Cần LLM điền nội dung nghiệp vụ thực tế)

---

## 1. NGUYÊN TẮC NGHIỆP VỤ ĐẶC THÙ NGÀNH ({domain.upper()})

<!-- BẮT BUỘC: Điền các thông tư, quy chuẩn, công thức tính toán hoặc logic chuyên môn sâu sắc của ngành {domain} vào đây. TUYỆT ĐỐI KHÔNG DÙNG CÂU VĂN SÁO RỖNG. -->

- **Quy tắc 1:** ...
- **Quy tắc 2:** ...

---

## 2. HƯỚNG DẪN THỰC THI CHI TIẾT
<!-- Điền các bước thao tác cụ thể kèm ví dụ thực tế -->
"""
        anti_patterns = [
            {"code": "AP-01", "name": "Bỏ Qua Kiểm Tra Đầu Vào", "forbidden_action": "Xử lý trực tiếp dữ liệu thô chưa qua làm sạch.", "correct_solution": "Luôn chạy bước xác thực schema trước khi thực thi."},
            {"code": "AP-02", "name": "Ảo Giác Số Liệu", "forbidden_action": "Tự suy diễn các chỉ số không có trong tài liệu gốc.", "correct_solution": "Đối chiếu nguồn SSOT rõ ràng trước khi trích dẫn."}
        ]
        output_template_md = f"""# Báo Cáo Đầu Ra Tiêu Chuẩn: {skill_name.replace('-', ' ').title()}

- **Mã sản phẩm:** `{skill_name.upper()}-OUT`
- **Ngày thực thi:** `{{{{ EXECUTION_DATE }}}}`
- **Trạng thái:** `{{{{ EXECUTION_STATUS }}}}`

---

## 1. TỔNG QUAN KẾT QUẢ THỰC HIỆN
- **Mục tiêu:** {desc}
- **Tóm tắt kết quả:** `{{{{ SUMMARY_OF_RESULTS }}}}`

---

## 2. CHI TIẾT TẠO PHẨM ĐẦU RA
| Thành Phần | Trạng Thái | Đường Dẫn Tệp | Ghi Chú |
| :--- | :---: | :--- | :--- |
| **Tạo phẩm 1** | PASS | `path/to/artifact` | Đạt chuẩn 100% |
"""

    # 4. Ghi SKILL.md
    hint = f"<{pos_triggers[0]}>" if pos_triggers else f"[{skill_name} <input>]"
    skill_md_lines = [
        "---",
        f"name: {skill_name}",
        f"version: 5.0.0",
        "license: MIT",
        "compatibility: \"Python 3.12+, Command Center Agentic OS, AAIF agentskills.io v1.0\"",
        f"description: {json.dumps(re.sub(r'\\s+', ' ', desc).strip()[:178], ensure_ascii=False)}",
        f"argument-hint: \"{hint}\"",
        "metadata:",
        "  cc.version: \"5.0.0\"",
        f"  cc.domain: \"{domain}\"",
        f"  cc.type: \"{skill_type}\"",
        f"  cc.aspects: \"{aspects_str}\"",
        "---",
        "",
        f"# {skill_name.replace('-', ' ').title()} — Sổ Tay Vận Hành (`v5.0.0`)",
        "",
        "<identity>",
        f"Kỹ năng chuẩn v5.0 ({skill_type}) cho lĩnh vực `{domain}`.",
        "</identity>",
    ]
    if office_dir is not None:
        rel_office = os.path.relpath(office_dir, target_dir).replace("\\", "/").rstrip("/")
        rel_skill_to_office_target = os.path.relpath(target_dir / "SKILL.md", office_dir).replace("\\", "/")
        created_office = _scaffold_living_office(
            office_dir,
            skill_name,
            domain,
            desc,
            rel_skill_to_office_target,
            target_dir=target_dir,
            allow_existing=not office_exists_nonempty,
        )
        if created_office:
            planned_office_files = created_office
        skill_md_lines.extend([
            "",
            "<office_gateway>",
            "## Văn Phòng Sống & Khế Ước Môi Trường",
            f"- [`JD.md`]({rel_office}/JD.md) · [`handoff.md`]({rel_office}/handoff.md) · [`Memory.md`]({rel_office}/Memory.md) · [`ToDo.md`]({rel_office}/ToDo.md) · [`reports/`]({rel_office}/reports/)",
            "</office_gateway>",
        ])
    skill_md_lines.extend([
        "",
        "<trigger_routing>",
        "## 1. Điều Kiện Kích Hoạt & Ranh Giới (Triggers & Boundaries)",
        f"- **Kích hoạt khi:** {', '.join(pos_triggers)}.",
        f"- **Không kích hoạt khi:** {neg_triggers[0] if neg_triggers else 'các câu hỏi giao tiếp thông thường'} *(bảo toàn ngân sách ngữ cảnh)*.",
        "",
        "### Các Nguyên Tắc Nhân Quả Cốt Lõi"
    ])
    for c in constraints:
        skill_md_lines.append(f"- 💡 **{c}**")

    skill_md_lines.extend([
        "",
        "---",
        "",
        "## 2. 🗺️ BẢN ĐỒ TRI THỨC BÚP BÊ NGA (PROGRESSIVE DISCLOSURE)",
        "",
        "Tài liệu này là mặt tiền chỉ dẫn. Để thực thi chuyên sâu, Agent bắt buộc phải tra cứu các tài liệu tham chiếu đính kèm:",
        "- 📖 **Hướng Dẫn Nghiệp Vụ Chuyên Sâu:** [`references/01_domain_guidelines.md`](references/01_domain_guidelines.md)",
        "- 🛡️ **Bảng Kiểm Lỗi & Chống Sai Sót:** [`references/02_anti_patterns_checklist.md`](references/02_anti_patterns_checklist.md)",
        "- 📋 **Khuôn Mẫu Đầu Ra Tiêu Chuẩn:** [`templates/output_template.md`](templates/output_template.md)"
    ])

    if plugin:
        skill_md_lines.append("- 🔌 **Bản Đồ Công Cụ Trung Lập:** [`CONNECTORS.md`](CONNECTORS.md) *(Trừu tượng hóa `~~category` cho các công cụ kết nối)*")

    if "4" in aspect_tokens:
        skill_md_lines.append(f"- ⚙️ **CLI Thực Thi Tất Định (Cấp 4):** [`{cli_rel_path}`]({cli_rel_path}) (`--dry-run --json`)")

    if aspect_tokens & {"7", "7A", "7B"}:
        mode_note = "7B (Swarm)" if "7B" in aspect_tokens else ("7A (Subagent/Workflow)" if "7A" in aspect_tokens else "Đa tác nhân")
        skill_md_lines.append(
            f"- 🤝 **Điều Phối Đa Tác Nhân (Khía cạnh {mode_note}):** Phân rã tác vụ phức tạp qua `invoke_subagent` hoặc `run_workflow` (`[Antigravity Native]`) theo hợp đồng `File-Path-Only`."
        )

    skill_md_lines.extend([
        "",
        "---",
        "",
        "## 3. 🚀 QUY TRÌNH THỰC THI TUẦN TỰ (EXECUTION RUNBOOK)",
        ""
    ])

    for p in phases:
        p_id = p.get("phase_id", 1)
        p_title = p.get("title", f"Giai đoạn {p_id}")
        p_obj = p.get("objective", "")
        p_actions = p.get("actions", [])
        p_deliv = p.get("deliverables", "Tạo phẩm đạt chuẩn.")

        skill_md_lines.extend([
            f"### Pha {p_id}: {p_title}",
            f"- **Mục tiêu:** {p_obj}",
            f"- **Hành động bắt buộc:**"
        ])
        for act in p_actions:
            skill_md_lines.append(f"  1. {act}")
        skill_md_lines.extend([
            f"- **Sản phẩm bàn giao:** {p_deliv}",
            ""
        ])

    skill_md_lines.extend([
        "---",
        "",
        "## 4. 🔍 KIỂM ĐỊNH CHẤT LƯỢNG & TỰ SỬA LỖI (QUALITY ASSURANCE)",
        "",
        "1. **Kiểm Tra Hợp Đồng Đầu Ra:** So sánh kết quả với mẫu tại `templates/output_template.md`.",
        "2. **Rà Soát Checklist Nghiệp Vụ:** Đảm bảo không vi phạm các mục trong `references/02_anti_patterns_checklist.md`.",
        "3. **Kiểm Tra Đường Dẫn:** Xác nhận 100% tệp tin liên quan đã được tạo lập đúng vị trí.",
        "</trigger_routing>",
        "",
        "## Gotchas (Các Điểm Hay Sai Thực Chiến)",
        "1. Không bỏ qua bước kiểm tra hợp đồng đầu vào/đầu ra và không sửa dữ liệu gốc ngoài phạm vi.",
        "",
        "---",
        "*(Sản phẩm được tạo bởi init_skill.py — `/skill` v5.0)*"
    ])

    (target_dir / "SKILL.md").write_text("\n".join(skill_md_lines), encoding="utf-8")
    (target_dir / "references" / "01_domain_guidelines.md").write_text(guidelines_md, encoding="utf-8")

    # 5. Ghi anti_patterns_checklist.md
    ap_lines = [
        f"# Bảng Kiểm Lỗi & Danh Mục Chống Sai Sót (Anti-Patterns Checklist)",
        f"",
        f"> Áp dụng cho: `{skill_name}` | Lĩnh vực: `{domain}`",
        f"",
        f"---",
        f"",
        f"## 🚫 DANH MỤC LỖI CẤM KỴ KHI THỰC THI",
        f"",
        f"| Mã Lỗi | Tên Lỗi | Hành Vi Cấm | Giải Pháp Chuẩn Bắt Buộc |",
        f"| :---: | :--- | :--- | :--- |"
    ]
    for ap in anti_patterns:
        ap_lines.append(f"| **{ap.get('code', 'AP-XX')}** | **{ap.get('name', '')}** | {ap.get('forbidden_action', '')} | {ap.get('correct_solution', '')} |")
    ap_lines.append("")
    (target_dir / "references" / "02_anti_patterns_checklist.md").write_text("\n".join(ap_lines), encoding="utf-8")

    # 6. Ghi output_template.md
    (target_dir / "templates" / "output_template.md").write_text(output_template_md, encoding="utf-8")

    # 7. Ghi scripts/README.md, evals/README.md và workflows/README.md (nếu --type workflow)
    scripts_readme = f"""# Thư Mục Scripts Tất Định: {skill_name}

Chứa các script Python / Bash phục vụ tính toán số học, gọi API hoặc validate schema tất định (Low Freedom).
"""
    (target_dir / "scripts" / "README.md").write_text(scripts_readme, encoding="utf-8")

    if "4" in aspect_tokens:
        cli_stub = (
            "#!/usr/bin/env python3\n"
            "# -*- coding: utf-8 -*-\n"
            f'"""Deterministic CLI entrypoint for {skill_name} (Aspect 4)."""\n\n'
            "from __future__ import annotations\n\n"
            "import argparse\n"
            "import json\n"
            "import sys\n\n\n"
            "def build_parser() -> argparse.ArgumentParser:\n"
            f'    parser = argparse.ArgumentParser(description="CLI for {skill_name}")\n'
            '    parser.add_argument("--dry-run", action="store_true", help="Preview action without side effects")\n'
            '    parser.add_argument("--json", action="store_true", help="Emit structured JSON output")\n'
            "    return parser\n\n\n"
            "def main() -> int:\n"
            "    args = build_parser().parse_args()\n"
            "    payload = {\n"
            f'        "skill": "{skill_name}",\n'
            '        "status": "dry-run" if args.dry_run else "ok",\n'
            '        "dry_run": bool(args.dry_run),\n'
            "    }\n"
            "    if args.json:\n"
            "        print(json.dumps(payload, ensure_ascii=False, indent=2))\n"
            "    else:\n"
            '        print(f"{payload[\'skill\']}: {payload[\'status\']}")\n'
            "    return 0\n\n\n"
            'if __name__ == "__main__":\n'
            "    raise SystemExit(main())\n"
        )
        (target_dir / cli_rel_path).write_text(cli_stub, encoding="utf-8")

    evals_readme = f"""# Kiểm Định Độ Nhạy Kích Hoạt & Smoke Eval: {skill_name}

- **Bước 1 (Smoke Eval cục bộ):** Chuẩn bị bộ tình huống thực tế dạng JSON và chạy thử `eval_trigger.py --heuristic --json` để kiểm tra lỗi cú pháp/ngữ cảnh cơ bản (KHÔNG dùng để kết luận xuất xưởng).
- **Bước 2 (Cổng 6 Holdout 60/40 — `F1 >= 0.85`):** Chuẩn bị tập `eval_queries.json` gồm 20 câu (10 Nên kích hoạt vs 10 Bẫy gần nghĩa), chia 60% Train / 40% Validation và kiểm định bằng `eval_trigger.py --with-llm` (`[Antigravity Native]`) hoặc `--prompt-only`.
"""
    (target_dir / "evals" / "README.md").write_text(evals_readme, encoding="utf-8")

    if skill_type == "workflow":
        workflows_readme = f"""# Dây Chuyền Quy Trình Cố Định Cấp 5: {skill_name}

- Đường ray cố định Cấp 5 (`--type workflow`) không cần dựng Văn phòng Sống 5 tệp.
- Cần đóng gói đủ 6 mảnh ghép: Bộ hẹn giờ, Bộ đón sự kiện, Động cơ chạy nền không tương tác, Dây chuyền khóa bước vào/ra (`workflows/*.py` theo khuôn `DYNAMIC_WORKFLOW_TEMPLATE.py` chạy bằng `run_workflow` `[Antigravity Native]`), Khóa chống chạy trùng, và Giám sát lỗi nền.
"""
        (target_dir / "workflows" / "README.md").write_text(workflows_readme, encoding="utf-8")

    # 8. Ghi CONNECTORS.md và .claude-plugin/plugin.json nếu là Plugin Bundle
    if plugin:
        connectors_md = f"""# Connectors — {skill_name.replace('-', ' ').title()}

## Cơ Chế Hoạt Động Của Trừu Tượng Hóa Công Cụ (Tool Abstraction)

Các tệp chỉ dẫn kỹ năng và quy trình sử dụng cú pháp tiền tố `~~category` làm **Placeholder** cho bất kỳ công cụ hoặc dịch vụ nào mà người dùng hoặc tổ chức kết nối trong danh mục đó.

Ví dụ:
- `~~project tracker` có thể là Linear, Asana, Jira hoặc ClickUp.
- `~~chat` có thể là Slack, Microsoft Teams hoặc Discord.
- `~~data warehouse` có thể là BigQuery, Snowflake, Databricks hoặc PostgreSQL.
- `~~crm` có thể là HubSpot, Salesforce hoặc Close.
- `~~cloud storage` có thể là Google Drive, OneDrive, S3 hoặc Box.

Nhờ cơ chế này, kỹ năng `{skill_name}` được may đo hoàn toàn **Phi Phụ Thuộc Nhà Cung Cấp (Tool-Agnostic)** — mô tả quy trình thực thi theo bản chất nghiệp vụ chứ không bị gắn cứng vào một sản phẩm phần mềm thương mại cụ thể.

---

## Danh Mục Connectors Của Gói Năng Lực Này

| Danh Mục (Category) | Ký Hiệu Placeholder | Máy Chủ MCP Mặc Định | Các Lựa Chọn Khác Được Hỗ Trợ |
| :--- | :--- | :--- | :--- |
| Quản lý công việc (Project Tracker) | `~~project tracker` | Linear | Asana, Jira, Monday, ClickUp |
| Kênh trao đổi (Chat / Messaging) | `~~chat` | Slack | Microsoft Teams, Discord |
| Kho dữ liệu (Data Warehouse) | `~~data warehouse` | BigQuery | Snowflake, Databricks, PostgreSQL |
| Quản trị quan hệ (CRM) | `~~crm` | HubSpot | Salesforce, Close, Pipedrive |
| Lưu trữ đám mây (Cloud Storage) | `~~cloud storage` | Google Drive | Box, OneDrive, SharePoint, S3 |

---

## Hướng Dẫn Sử Dụng Trong Quy Trình & Kịch Bản

1. **Trong văn bản chỉ dẫn (Runbook / SKILL.md):**
   - Viết: *"Truy vấn dữ liệu từ `~~project tracker` và gửi thông báo tổng hợp vào `~~chat`."*
   - Tuyệt đối tránh viết cứng: *"Mở Jira và gửi tin nhắn vào Slack."*

2. **Khi triển khai thực tế (Customization / Onboarding):**
   - Agent hoặc script cài đặt sẽ tự động quét các placeholder `~~` và ánh xạ tới công cụ thực tế mà môi trường đã tích hợp.
   - Đảm bảo các MCP server tương ứng đã được kích hoạt trong cấu hình client.
"""
        (target_dir / "CONNECTORS.md").write_text(connectors_md, encoding="utf-8")

        plugin_dir = target_dir / ".claude-plugin"
        plugin_dir.mkdir(exist_ok=True)
        manifest = {
            "name": skill_name,
            "version": "1.0.0",
            "description": desc,
            "author": {
                "name": "AI_FactoryArchitect (@FactoryArchitect)"
            },
            "license": "MIT",
            "keywords": [
                domain,
                skill_name.replace("-", " "),
                "skill",
                "workflow",
                "antigravity"
            ]
        }
        (plugin_dir / "plugin.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if as_json:
        print(json.dumps({
            "status": "created",
            "skill_type": skill_type,
            "cc_aspects": aspects_str,
            "skill_name": skill_name,
            "target_dir": str(target_dir),
            "office_dir": str(office_dir) if office_dir else None,
            "backup_path": str(skill_backup_entry) if skill_backup_entry else None,
            "office_backup_path": str(office_backup_entry) if office_backup_entry else None,
            "files": planned_files,
            "office_files": planned_office_files,
        }, ensure_ascii=False, indent=2))
    else:
        print("✅ Đã khởi tạo thành công cấu trúc v5.0:")
        print(f"   ✓ {target_dir.name}/SKILL.md")
        print(f"   ✓ {target_dir.name}/references/01_domain_guidelines.md")
        print(f"   ✓ {target_dir.name}/references/02_anti_patterns_checklist.md")
        print(f"   ✓ {target_dir.name}/templates/output_template.md")
        print(f"   ✓ {target_dir.name}/scripts/README.md")
        if "4" in aspect_tokens:
            print(f"   ✓ {target_dir.name}/{cli_rel_path}")
        if office_dir:
            print(f"   ✓ Văn phòng Sống 5 hồ sơ tại: {office_dir}")
        if plugin:
            print(f"   ✓ {target_dir.name}/CONNECTORS.md (Tool Abstraction ~~category)")
            print(f"   ✓ {target_dir.name}/.claude-plugin/plugin.json (Marketplace Manifest)")
        print(f"\n👉 Sẵn sàng kiểm toán bằng: python .agents/skills/skill/scripts/lint_skill_package.py --path {target_dir} --strict-v5")
    return target_dir


def main():
    parser = argparse.ArgumentParser(description="Khởi tạo bộ khung Skill / AI Agent chuẩn v5.0.")
    parser.add_argument("name", help="Tên skill định dạng kebab-case (VD: seo-audit-pro, docker-deployer)")
    parser.add_argument("--type", dest="skill_type", choices=("skill", "agent", "workflow"), default="skill", help="Loại gói cần tạo (mặc định skill)")
    parser.add_argument("--aspects", default=None, help="Danh sách Khía cạnh phi tuyến tính CSV (VD: '3', '3,4,5', '2,3,4,6', '2,3,4,6,7B')")
    parser.add_argument("--office", default=None, help="Đường dẫn Văn phòng Sống (dùng khi --type agent)")
    parser.add_argument("--domain", "-d", default="general", help="Lĩnh vực nghiệp vụ (finance, education, tech...)")
    parser.add_argument("--path", "-p", default=".", help="Thư mục cha chứa skill")
    parser.add_argument("--intent", "-i", default="", help="Mô tả ý đồ nghiệp vụ của người dùng")
    parser.add_argument("--with-llm", action="store_true", help="[Antigravity Native] Gửi lệnh qua Agy CLI để LLM điền nhận thức (dùng --prompt-only ngoài Antigravity)")
    parser.add_argument("--prompt-only", action="store_true", help="Chỉ xuất Meta-Prompt để Agent bóc tách thủ công")
    parser.add_argument("--plugin", action="store_true", help="Khởi tạo dưới hình thái Full Plugin Bundle tương thích Anthropic Marketplace (có .claude-plugin/plugin.json và CONNECTORS.md)")
    parser.add_argument("--dry-run", action="store_true", help="Xem trước danh sách tệp dự kiến tạo mà không ghi xuống đĩa")
    parser.add_argument("--force", action="store_true", help="Cho phép ghi đè nếu thư mục đích đã tồn tại (sao lưu an toàn kèm manifest.json ngoài .agents/skills/)")
    parser.add_argument("--backup-dir", default=None, help="Thư mục tùy chọn lưu bản sao lưu khi dùng --force")
    parser.add_argument("--verified-report", default=None, help="Đường dẫn JSON báo cáo kiểm định PASS/SHIP_READY bắt buộc khi ghi đè kỹ năng cốt lõi")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON sạch")

    args = parser.parse_args()
    init_skill(
        skill_name=args.name,
        domain=args.domain,
        parent_path=args.path,
        user_intent=args.intent,
        with_llm=args.with_llm,
        prompt_only=args.prompt_only,
        plugin=args.plugin,
        dry_run=args.dry_run,
        force=args.force,
        as_json=args.json,
        skill_type=args.skill_type,
        office_path=args.office,
        backup_dir=args.backup_dir,
        verified_report=args.verified_report,
        aspects=args.aspects,
    )


if __name__ == "__main__":
    main()
