#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lint Skill Package v5.0 (Linter Hợp Nhất Cho Agent Skills, Agent JD, Workflows & AGENTS.md)
Tích hợp: A.S.G.A. v1.0 (S.T.N. <= 180/200, shortest-first budget, SSOT 11-root check,
subskills depth <= 1, UTF-8/no-BOM/no-mojibake, AGENTS.md <= 8 KB) +
Virtual Employee v5.0 (--strict-v5, <office_gateway> relative links, JD <environment_and_paths>
& <wakeup_and_schedule>, POSIX/Windows code paths allowed, zero-regression compatibility).

Usage:
    python lint_skill_package.py --path <path_to_skill_directory> [--strict-v5] [--json]
    python lint_skill_package.py --jd <path_to_JD.md> [--strict-v5] [--json]
    python lint_skill_package.py --workflow <path_to_workflow.md> [--json]
    python lint_skill_package.py --all-skills <skills_dir> [--strict-v5] [--json]
    python lint_skill_package.py --check-agents-md <path_to_AGENTS.md> [--json]
"""

from __future__ import annotations

import argparse
import ast
from datetime import datetime, timezone
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


# Bảng số liệu chuẩn 8 trụ cột + v5.0
RECEPTION_WARN_LINES = 150
RECEPTION_ERROR_LINES = 250
LIBRARY_WARN_LINES = 300
LIBRARY_ERROR_LINES = 500
JD_WARN_LINES = 150
JD_ERROR_LINES = 250
AGENTS_MD_MAX_BYTES = 8192
STN_MAX_DEFAULT = 180
STN_MAX_HUB = 200
BUDGET_TARGET_CHARS = 35000
BUDGET_HARD_CHARS = 52500

OFFICIAL_AGENT_SKILLS = frozenset({
    "planner", "auditor", "strategy", "architecture", "media", "social",
    "fac-game-studio", "fac-knowledge", "fac-knowledge-curator", "fac-meeting",
    "audio", "offer", "writing", "messaging", "builder", "workspace",
    "devops", "edu-audit", "edu-orchestrator", "edu-writing", "registry", "assistant",
    "skill", "solution", "topomkt",
})

CORE_PINNED_SKILLS = frozenset({"skill", "rm", "asi", "audit", "folder", "sec", "factory"})

MOJIBAKE_MARKERS = ("\ufffd", "â€”", "â€“", "â€™", "â€œ", "Ã—")


def _static_prompt_chars(expr: Optional[ast.AST], var_chars: Dict[str, int]) -> int:
    """Ước lượng độ dài chuỗi prompt tĩnh trong AST (hằng chuỗi, f-string, phép cộng, biến gán tĩnh)."""
    if expr is None:
        return 0
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return len(expr.value)
    if isinstance(expr, ast.JoinedStr):
        return sum(
            len(val.value)
            for val in expr.values
            if isinstance(val, ast.Constant) and isinstance(val.value, str)
        )
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
        return _static_prompt_chars(expr.left, var_chars) + _static_prompt_chars(expr.right, var_chars)
    if isinstance(expr, ast.Name):
        return var_chars.get(expr.id, 0)
    return 0


def _analyze_workflow_harness(wf_txt: str, wf_tree: ast.AST) -> Dict[str, Any]:
    """Đo lượng prompt tĩnh trong các lệnh agent() và kiểm tra liên kết về SKILL.md của kỹ năng gốc."""
    var_chars: Dict[str, int] = {}
    for node in ast.walk(wf_tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            c_len = _static_prompt_chars(node.value, var_chars)
            if c_len > 0:
                name = node.targets[0].id
                var_chars[name] = max(var_chars.get(name, 0), c_len)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            c_len = _static_prompt_chars(node.value, var_chars)
            if c_len > 0:
                name = node.target.id
                var_chars[name] = max(var_chars.get(name, 0), c_len)

    agent_calls = 0
    hardcoded_prompt_chars = 0
    for node in ast.walk(wf_tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "agent":
            agent_calls += 1
            prompt_expr: Optional[ast.AST] = None
            for kw in node.keywords:
                if kw.arg == "prompt":
                    prompt_expr = kw.value
                    break
            if prompt_expr is None and node.args:
                prompt_expr = node.args[0]
            hardcoded_prompt_chars += _static_prompt_chars(prompt_expr, var_chars)

    return {
        "agent_calls": agent_calls,
        "hardcoded_prompt_chars": hardcoded_prompt_chars,
        "has_skill_md_ref": ("SKILL.md" in wf_txt),
    }

# 4 nhóm nội dung bắt buộc + 1 nhóm nên có của JD.md
JD_CONTENT_GROUPS = [
    ("Định danh", True, ["identity", "role"], r"căn cước|định danh|identity"),
    (
        "Sứ mệnh và quyền hạn",
        True,
        ["autonomy_scope", "mission_and_autonomy", "core_mission", "trigger_routing", "authority_matrix"],
        r"sứ mệnh|mission|autonomy|tự trị|quyền hạn|thẩm quyền",
    ),
    ("Công cụ", True, ["tool_bag", "tool_whitelist", "tools_and_scripts"], r"công cụ|tool"),
    (
        "Phối hợp và bàn giao",
        True,
        ["interaction_contract", "Collaboration_And_Handover", "composition_contract"],
        r"phối hợp|bàn giao|handover|collaboration|interaction",
    ),
    (
        "Lằn ranh và nghiệm thu",
        False,
        ["redlines_and_quality_bar", "operating_rules", "output_and_audit_gates", "decision_tree", "workflow_and_gates"],
        r"lằn ranh|ranh giới đỏ|redline|nghiệm thu|definition of done|guardrail|chốt chặn",
    ),
]


def detect_jd_content_groups(content: str):
    """Trả về danh sách (tên nhóm, bắt buộc?, có mặt?) theo thẻ XML hoặc tiêu đề ##/###."""
    headings = "\n".join(re.findall(r"(?m)^#{2,3}\s+(.+)$", content)).lower()
    result = []
    for name, required, tags, heading_kw in JD_CONTENT_GROUPS:
        has_tag = any(f"<{t}>" in content for t in tags)
        has_heading = bool(re.search(heading_kw, headings))
        result.append((name, required, has_tag or has_heading))
    return result


NEG_CLAUSE_START_RE = re.compile(
    r"(?:không dùng|cấm dùng|không gọi|không kích hoạt|khi nào không|trừ khi|"
    r"do not use|don't use|do not trigger|not for|never use|không áp dụng|ngoài phạm vi)",
    re.IGNORECASE,
)
POS_TRIGGER_RE = re.compile(
    r"(?:(?<!người\s)(?<!sử\s)\bdùng\s+(?:khi|cho|để)\b|"
    r"\bkhi\s+cần\b|\bkích\s+hoạt\s+khi\b|\bphù\s+hợp\s+khi\b|"
    r"\bchỉ\s+(?:dùng|gọi)\s+khi\b|\báp\s+dụng\s+khi\b|"
    r"\btrigger\s+on\b|\buse\s+(?:when|for)\b|\brun\s+when\b|\bonly\s+when\b)",
    re.IGNORECASE,
)
DESC_INTERNAL_ID_RE = re.compile(
    r"\b(?:INTERNAL-\d+|SOP-[A-Z0-9-]+)\b"
)
DESC_INFRA_LEAK_RE = re.compile(
    r"(?::\d{4,5}\b|\bAcer\b|\bUbuntu\b|\blocalhost\b|127\.0\.0\.1)"
)
DESC_CROSS_REF_RE = re.compile(
    r"(?<![A-Za-z0-9_.:/-])/([a-z][a-z0-9-]{1,50})(?![A-Za-z0-9_*-]|:\*)"
)


def _extract_frontmatter_raw(content: str) -> Tuple[Optional[str], List[str]]:
    lines = content.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return None, []
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return None, []
    fm_lines = lines[1:end_idx]
    return "\n".join(fm_lines), fm_lines


def validate_yaml_frontmatter_syntax(fm_raw: Optional[str]) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Kiểm chứng cú pháp YAML frontmatter thật bằng PyYAML và từ chối mọi khóa bị lặp."""
    if fm_raw is None:
        return None, "Thiếu khối YAML Frontmatter (--- ... ---)."
    if yaml is None:
        return None, None

    class _UniqueKeySafeLoader(yaml.SafeLoader):
        pass

    def _no_dup_mapping(loader: Any, node: Any, deep: bool = False) -> Dict[Any, Any]:
        mapping: Dict[Any, Any] = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in mapping:
                line_hint = f" (line {key_node.start_mark.line + 2} in SKILL.md)" if getattr(key_node, "start_mark", None) else ""
                raise yaml.constructor.ConstructorError(
                    None,
                    None,
                    f"Duplicate YAML key '{key}'{line_hint}",
                    getattr(key_node, "start_mark", None),
                )
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    _UniqueKeySafeLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_dup_mapping)
    try:
        parsed = yaml.load(fm_raw, Loader=_UniqueKeySafeLoader)
    except yaml.YAMLError as exc:
        first_line = str(exc).splitlines()[0].strip() if str(exc) else "YAML syntax error"
        return None, first_line
    if parsed is None:
        return {}, None
    if not isinstance(parsed, dict):
        return None, "YAML Frontmatter phải là đối tượng key: value."
    return parsed, None


def split_description_clauses(desc: str) -> Tuple[str, str]:
    """Tách phần dương và phần phủ định trong description để tránh khớp nhầm từ 'dùng'."""
    m = NEG_CLAUSE_START_RE.search(desc or "")
    if not m:
        return (desc or "").strip(), ""
    return (desc[:m.start()]).strip(), (desc[m.start():]).strip()


def _is_hub_skill(skill_dir: Path, has_subskills: bool) -> bool:
    """Xác định thống nhất kỹ năng đầu mối (ngưỡng 200 ký tự) theo YAML subskills hoặc thư mục subskills/."""
    return bool(has_subskills or (skill_dir / "subskills").is_dir())


def analyze_description_quality(
    desc: str,
    skill_name: str,
    is_hub: bool = False,
    has_when_to_use: bool = False,
    yaml_error: Optional[str] = None,
) -> Dict[str, Any]:
    """Đánh giá đồng bộ S.T.N., cú pháp YAML, khiếu tự quy chiếu, mã nội bộ và rò hạ tầng."""
    max_len = STN_MAX_HUB if is_hub else STN_MAX_DEFAULT
    pos_part, neg_part = split_description_clauses(desc)
    findings: List[Dict[str, str]] = []

    if yaml_error:
        findings.append({
            "code": "YAML_SYNTAX",
            "severity": "ERROR",
            "message": f"[YAML Syntax] Khối YAML Frontmatter không hợp lệ theo PyYAML: {yaml_error}",
        })
    if has_when_to_use:
        findings.append({
            "code": "DEPRECATED_WHEN_TO_USE",
            "severity": "V5",
            "message": "[Deprecated Field] YAML chứa 'when_to_use' (đã loại khỏi chuẩn v5.0 vì Antigravity không nạp vào <skills>; dồn tín hiệu vào description).",
        })
    if desc:
        if len(desc) < 30:
            findings.append({
                "code": "SHORT_DESC",
                "severity": "WARN",
                "message": "Mô tả 'description' quá ngắn (< 30 ký tự), Agent khó nhận diện intent.",
            })
        if len(desc) > max_len:
            findings.append({
                "code": "OVER_STN_MAX",
                "severity": "STN",
                "message": f"[S.T.N. Budget] YAML description dài {len(desc)} ký tự > ngưỡng {max_len} ({'Hub' if is_hub else 'Standard'}).",
            })
        if not neg_part:
            findings.append({
                "code": "MISSING_NEGATIVE_TRIGGER",
                "severity": "V5_OR_VIRTUAL",
                "message": "Description thiếu 'Negative Triggers' (nói rõ khi nào KHÔNG ĐƯỢC DÙNG).",
            })
        if not POS_TRIGGER_RE.search(pos_part):
            findings.append({
                "code": "MISSING_POSITIVE_TRIGGER",
                "severity": "V5",
                "message": "[S.T.N. Positive Trigger] Description thiếu vế dương (nói rõ DÙNG KHI NÀO bằng ngôn ngữ tự nhiên).",
            })
        circ_hits = re.findall(rf"(?<![A-Za-z0-9_-])/{re.escape(skill_name)}(?![A-Za-z0-9_-])", desc, re.IGNORECASE)
        if circ_hits:
            findings.append({
                "code": "DESCRIPTION_CIRCULAR",
                "severity": "V5",
                "message": f"[Description Circular] Description tự quy chiếu '/{skill_name}' gây lãng phí ngân sách ký tự.",
            })
        id_hits = DESC_INTERNAL_ID_RE.findall(desc)
        if id_hits:
            findings.append({
                "code": "DESCRIPTION_INTERNAL_ID",
                "severity": "V5",
                "message": f"[Description Internal ID] Description chứa mã nội bộ {sorted(set(id_hits))}; chuyển mã chủ quản sang metadata.cc.owner.",
            })
        infra_hits = DESC_INFRA_LEAK_RE.findall(desc)
        if infra_hits:
            findings.append({
                "code": "DESCRIPTION_INFRA_LEAK",
                "severity": "V5",
                "message": f"[Description Infra Leak] Description rò rỉ thông tin máy cá nhân hoặc cổng nội bộ {sorted(set(infra_hits))}.",
            })

    return {
        "len": len(desc),
        "max_len": max_len,
        "pos_part": pos_part,
        "neg_part": neg_part,
        "findings": findings,
    }


def parse_yaml_frontmatter_fields(content: str) -> Tuple[Optional[str], str, str, bool]:
    """Trả về (frontmatter_raw, name, description_clean, has_subskills)."""
    fm_raw, fm_lines = _extract_frontmatter_raw(content)
    if fm_raw is None:
        return None, "", "", False

    has_subskills = any(l.startswith("subskills:") for l in fm_lines)
    fm_dict, yaml_err = validate_yaml_frontmatter_syntax(fm_raw)
    if fm_dict is not None and yaml_err is None:
        name = str(fm_dict.get("name") or "").strip()
        desc = str(fm_dict.get("description") or "").strip()
        has_subskills = has_subskills or (isinstance(fm_dict.get("subskills"), list) and len(fm_dict["subskills"]) > 0)
        return fm_raw, name, re.sub(r"\s+", " ", desc).strip(), has_subskills

    name = ""
    desc = ""
    i = 0
    while i < len(fm_lines):
        l = fm_lines[i]
        if l.startswith("name:"):
            name = l.split(":", 1)[1].strip().strip("\"'")
        elif l.startswith("description:"):
            val = l.split(":", 1)[1].strip()
            if val in (">", "|", ">-", "|-"):
                blk: List[str] = []
                i += 1
                while i < len(fm_lines) and (fm_lines[i].startswith("  ") or fm_lines[i].strip() == ""):
                    blk.append(fm_lines[i].strip())
                    i += 1
                desc = " ".join(x for x in blk if x)
                continue
            else:
                desc = val.strip("\"'")
        i += 1
    desc_clean = re.sub(r"\s+", " ", desc).strip()
    return fm_raw, name, desc_clean, has_subskills


def check_agents_md_budget(agents_md_path: Path) -> Dict[str, Any]:
    """Kiểm tra dung lượng AGENTS.md <= 8 KB (8,192 bytes) & sạch UTF-8."""
    p = Path(agents_md_path).resolve()
    if not p.is_file():
        return {"path": str(p), "exists": False, "size_bytes": 0, "max_bytes": AGENTS_MD_MAX_BYTES, "passed": False, "errors": [f"Không tồn tại: {p}"]}
    raw = p.read_bytes()
    errs: List[str] = []
    if raw.startswith(b"\xef\xbb\xbf"):
        errs.append("AGENTS.md chứa UTF-8 BOM.")
    try:
        txt = raw.decode("utf-8")
        for mk in MOJIBAKE_MARKERS:
            if mk in txt:
                errs.append(f"AGENTS.md chứa lỗi mojibake {repr(mk)}.")
                break
    except UnicodeDecodeError as e:
        errs.append(f"AGENTS.md không phải UTF-8 hợp lệ: {e}")

    size = len(raw)
    if size > AGENTS_MD_MAX_BYTES:
        errs.append(f"AGENTS.md vượt trần {AGENTS_MD_MAX_BYTES} bytes ({size} bytes).")
    return {"path": str(p), "exists": True, "size_bytes": size, "max_bytes": AGENTS_MD_MAX_BYTES, "passed": len(errs) == 0, "errors": errs}


def _find_cc_workspace_root(start: Path) -> Optional[Path]:
    """Locate workspace root across `.agents/skills`, `skills`, and `shared_skills` (never adopt Path.home())."""
    home_resolved = Path.home().resolve()
    candidates = [
        p for p in [start, *start.parents]
        if p.resolve() != home_resolved
        and ((p / ".agents" / "skills").is_dir() or (p / "skills").is_dir() or (p / "shared_skills").is_dir())
    ]
    if not candidates:
        return None
    for cand in candidates:
        if (cand / ".agents" / "AGENTS.md").is_file() or (cand / "workspace_ops").is_dir():
            return cand
    return candidates[0]


def simulate_skills_budget(skills_dir: Any, hard_limit: int = BUDGET_HARD_CHARS, target_limit: int = BUDGET_TARGET_CHARS) -> Dict[str, Any]:
    """Mô phỏng đóng gói shortest-first cho toàn bộ kỹ năng trong Kho Gốc + `.agents/skills` + builtin skills."""
    entries: List[Tuple[int, str]] = []
    scan_roots: List[Path] = []
    if isinstance(skills_dir, (list, tuple, set)):
        raw_roots = [Path(p).resolve() for p in skills_dir]
    else:
        primary = Path(skills_dir).resolve()
        raw_roots = [primary]
        ws_root = _find_cc_workspace_root(primary)
        if ws_root is not None:
            vault_cand = (ws_root / "shared_skills").resolve()
            legacy_cand = (ws_root / ".agents" / "skills").resolve()
            if vault_cand.is_dir() and vault_cand not in raw_roots and primary == legacy_cand:
                raw_roots.insert(0, vault_cand)
            elif legacy_cand.is_dir() and legacy_cand not in raw_roots and primary == vault_cand:
                raw_roots.append(legacy_cand)
    for r in raw_roots:
        if r not in scan_roots:
            scan_roots.append(r)
    builtin_dir = Path.home() / ".gemini" / "antigravity" / "builtin" / "skills"
    if builtin_dir.exists() and builtin_dir.resolve() not in scan_roots:
        scan_roots.append(builtin_dir.resolve())

    seen_skill_names: set[str] = set()
    for root in scan_roots:
        if not root.exists():
            continue
        for d in sorted(root.iterdir(), key=lambda x: x.name):
            sm = d / "SKILL.md"
            if d.is_dir() and sm.is_file():
                if d.name in seen_skill_names and root != builtin_dir.resolve():
                    continue
                seen_skill_names.add(d.name)
                txt = sm.read_text(encoding="utf-8", errors="ignore")
                _, name, desc, _ = parse_yaml_frontmatter_fields(txt)
                line = f"- {name or d.name} ({sm}): {desc}"
                entries.append((len(line) + 1, name or d.name))

    total_chars = sum(l for l, _ in entries)
    used = 0
    kept: List[str] = []
    evicted: List[str] = []
    pinned_entries = sorted((e for e in entries if e[1] in CORE_PINNED_SKILLS), key=lambda x: (x[0], x[1]))
    other_entries = sorted((e for e in entries if e[1] not in CORE_PINNED_SKILLS), key=lambda x: (x[0], x[1]))
    for l_len, name in [*pinned_entries, *other_entries]:
        if used + l_len <= hard_limit:
            used += l_len
            kept.append(name)
        else:
            evicted.append(name)
    return {
        "skills_scanned": len(entries),
        "total_chars": total_chars,
        "hard_limit": hard_limit,
        "target_limit": target_limit,
        "under_hard_limit": total_chars <= hard_limit,
        "under_target_limit": total_chars <= target_limit,
        "kept_count": len(kept),
        "evicted": evicted,
    }


def _strip_code_spans(text: str) -> str:
    txt = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    return re.sub(r"`[^`\n]+`", "", txt)


def _parse_cc_metadata(fm_raw: Optional[str], flags: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
    """Trích xuất các khóa metadata cc.* từ YAML frontmatter, hỗ trợ chuỗi CSV và danh sách YAML."""
    out: Dict[str, str] = {}
    if not fm_raw:
        return out
    lines = fm_raw.splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"^(\s*)(cc\.[a-zA-Z0-9_.-]+)\s*:\s*(.*)$", lines[i])
        if not m:
            i += 1
            continue
        key = m.group(2).strip()
        raw_val = m.group(3).strip()
        qm = re.match(r"""^(['"])(.*?)\1(?:\s*(?:#.*)?)?$""", raw_val)
        if qm:
            out[key] = qm.group(2).strip()
            i += 1
            continue
        val_no_comment = re.sub(r"(?:^|\s+)#.*$", "", raw_val).strip()
        if val_no_comment == "":
            items: List[str] = []
            j = i + 1
            while j < len(lines):
                sub_line = lines[j]
                if sub_line.strip() == "" or sub_line.lstrip().startswith("#"):
                    j += 1
                    continue
                item_m = re.match(r"^\s*-\s+(.+)$", sub_line)
                if item_m:
                    item_val = re.sub(r"(?:^|\s+)#.*$", "", item_m.group(1)).strip().strip("\"'")
                    if item_val:
                        items.append(item_val)
                    j += 1
                else:
                    break
            if items:
                out[key] = ",".join(items)
                if key == "cc.aspects" and flags is not None:
                    flags["cc.aspects_non_string"] = True
                i = j
                continue
            out[key] = ""
            i += 1
            continue
        if val_no_comment.startswith("[") and val_no_comment.endswith("]"):
            inner = val_no_comment[1:-1]
            items = [part.strip().strip("\"'") for part in inner.split(",") if part.strip().strip("\"'")]
            out[key] = ",".join(items)
            if key == "cc.aspects" and flags is not None:
                flags["cc.aspects_non_string"] = True
            i += 1
            continue
        out[key] = val_no_comment
        if key == "cc.aspects" and flags is not None:
            flags["cc.aspects_non_string"] = True
        i += 1
    return out


def _parse_aspects_spec(raw: str) -> Tuple[Optional[Set[int]], Optional[str], List[str]]:
    """Phân tích chuỗi cc.aspects ('2,3,4,6' / '2,3,4,6,7B') thành tập số 1..7, coordination_mode và danh sách lỗi."""
    if not isinstance(raw, str) or not raw.strip():
        return None, None, ["[AAIF Metadata] Giá trị cc.aspects không được rỗng."]
    tokens = [tok.strip() for tok in re.split(r"[\s,]+", raw.strip()) if tok.strip()]
    if not tokens:
        return None, None, ["[AAIF Metadata] Giá trị cc.aspects không được rỗng."]
    aspects: Set[int] = set()
    raw_tokens_upper: Set[str] = set()
    coord_mode: Optional[str] = None
    errs: List[str] = []
    for tok in tokens:
        up = tok.upper()
        if up in {"1", "2", "3", "4", "5", "6", "7"}:
            raw_tokens_upper.add(up)
            aspects.add(int(up))
        elif up in {"7A", "7B"}:
            raw_tokens_upper.add(up)
            aspects.add(7)
            if coord_mode is not None and coord_mode != up:
                errs.append("[AAIF Metadata] Không thể đồng thời khai báo cả 7A và 7B trong cc.aspects.")
            else:
                coord_mode = up
        else:
            errs.append(f"[AAIF Metadata] Mã khía cạnh không hợp lệ '{tok}' (chỉ chấp nhận 1..7, 7A, 7B).")
    if "7" in raw_tokens_upper and coord_mode is not None:
        errs.append(
            f"[Redundant Aspect 7] Không khai báo đồng thời '7' cùng với '{coord_mode}' trong cc.aspects (chỉ chọn '7A' hoặc '7B')."
        )
    if errs:
        return None, None, errs
    return aspects, coord_mode, []


def _strip_frontmatter(text: str) -> str:
    """Trả về phần thân SKILL.md sau khối YAML frontmatter (nếu có)."""
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return text
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "\n".join(lines[idx + 1 :])
    return text


def _strip_gotchas_section(skill_body: str) -> str:
    """Loại bỏ mục ## Gotchas / ### Gotchas để tránh đếm nhầm ví dụ cảnh báo thành Khía cạnh 4/6."""
    kept: List[str] = []
    in_gotchas = False
    gotchas_level = 0
    for line in skill_body.splitlines():
        hm = re.match(r"^(#{1,3})\s+(.*)$", line)
        if not in_gotchas:
            if hm and len(hm.group(1)) >= 2 and "gotcha" in hm.group(2).lower():
                in_gotchas = True
                gotchas_level = len(hm.group(1))
                continue
            kept.append(line)
        else:
            if hm and len(hm.group(1)) <= gotchas_level:
                in_gotchas = False
                kept.append(line)
            elif re.match(r"^\s*</[a-zA-Z0-9_-]+>\s*$", line):
                in_gotchas = False
                kept.append(line)
    return "\n".join(kept)


def _has_scheduled_wakeup_in_linked_jd(skill_dir: Path, skill_text: str) -> bool:
    """Kiểm tra khối <wakeup_and_schedule> trong JD.md liên kết có lịch chạy nền/định kỳ khác On-demand hay không."""
    gw_match = re.search(r"<office_gateway>(.*?)</office_gateway>", skill_text, re.DOTALL)
    search_zone = gw_match.group(1) if gw_match else _strip_code_spans(skill_text)
    jd_links = re.findall(r"\[[^\]]*\]\(([^)]*JD\.md(?:#[^)]*)?)\)", search_zone)
    schedule_pat = re.compile(
        r"\b(cron|crontab|webhook|daemon|systemd|onlogon|24/7)\b"
        r"|chạy\s+nền|lịch\s+định\s+kỳ|định\s+kỳ|hàng\s+ngày|\*/\d+|\b\d{1,2}:\d{2}\b",
        re.IGNORECASE,
    )
    for raw_link in jd_links:
        clean_link = raw_link.split("#")[0].strip()
        if not clean_link or clean_link.startswith(("http://", "https://", "file:///")):
            continue
        jd_path = (skill_dir / clean_link).resolve()
        if not jd_path.is_file():
            continue
        jd_txt = jd_path.read_text(encoding="utf-8", errors="ignore")
        wake_m = re.search(r"<wakeup_and_schedule>(.*?)</wakeup_and_schedule>", jd_txt, re.DOTALL)
        if not wake_m:
            continue
        wake_clean = re.sub(r"(?im)không\s+(?:dùng|chạy|có|kích\s+hoạt)[^\n.;]*", "", wake_m.group(1))
        if schedule_pat.search(wake_clean):
            return True
    return False


def _detect_external_tool_signals(skill_md_text: str) -> List[str]:
    """Quét SKILL.md (đã bỏ frontmatter và Gotchas) phát hiện dấu hiệu gọi công cụ ngoài (chống gắn mác Khía cạnh 2 giả)."""
    signals: List[str] = []
    if re.search(r"\b(call_mcp_tool|run_command|write_file|edit_file)\b", skill_md_text):
        signals.append("agent_tool_call")
    if re.search(r"```(?:bash|sh|cmd|powershell)\s*\n[^`\n]+", skill_md_text, re.IGNORECASE):
        signals.append("shell_codeblock")
    if re.search(r"\b(mcp__|AGY_ACCOUNT|webhook)\b", skill_md_text):
        signals.append("external_connector")
    return signals


class SkillLinter:
    def __init__(
        self,
        skill_path: str,
        strict_v5: bool = False,
        strict_stn: bool = False,
        adapter_registry: Optional[Path] = None,
        strict_changelog: bool = False,
    ):
        self.skill_dir = Path(skill_path).resolve()
        self.strict_v5 = strict_v5
        self.strict_stn = strict_stn or strict_v5
        self.strict_changelog = strict_changelog
        env_reg = os.environ.get("CC_ADAPTER_REGISTRY", "").strip()
        self.adapter_registry = Path(adapter_registry).resolve() if adapter_registry else (Path(env_reg).resolve() if env_reg else None)
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.passes: List[str] = []
        self.cli_telemetry: Dict[str, Any] = {}

        skill_file = self.skill_dir / "SKILL.md"
        has_skill_md = skill_file.is_file()
        text = skill_file.read_text(encoding="utf-8", errors="ignore") if has_skill_md else ""
        fm_raw, _, _, _ = parse_yaml_frontmatter_fields(text)
        cc_meta_flags: Dict[str, Any] = {}
        self.cc_meta = _parse_cc_metadata(fm_raw, flags=cc_meta_flags)
        self.is_subskill = (self.skill_dir.parent.name == "subskills") or bool(
            fm_raw and re.search(r"^user-invocable:\s*false\b", fm_raw, re.MULTILINE)
        )
        prose_only = _strip_code_spans(text)
        has_agent_marker = bool(re.search(r"offices|JD\.md|<office_gateway>", prose_only))
        has_office_gateway_tag = "<office_gateway>" in prose_only
        has_structural_agent_evidence = has_agent_marker or (self.skill_dir.name in OFFICIAL_AGENT_SKILLS)
        explicit_type = self.cc_meta.get("cc.type", "").strip().lower()

        self.aspect_metadata_warnings: List[str] = []
        self.aspect_metadata_strict_warnings: List[str] = []
        self.aspect_syntax_errors: List[str] = []
        declared_aspects: Optional[Set[int]] = None
        self.coordination_mode: Optional[str] = None

        if "cc.aspects" in self.cc_meta:
            if cc_meta_flags.get("cc.aspects_non_string"):
                self.aspect_metadata_strict_warnings.append(
                    '[AAIF Metadata] Giá trị cc.aspects nên đặt trong chuỗi có ngoặc kép (ví dụ "2,3,4,6") để tương thích chuẩn AAIF agentskills.io.'
                )
            declared_aspects, self.coordination_mode, aspect_errs = _parse_aspects_spec(self.cc_meta["cc.aspects"])
            if aspect_errs:
                self.aspect_syntax_errors.extend(aspect_errs)
        elif "cc.maturity_tier" in self.cc_meta:
            declared_tier_raw = self.cc_meta.get("cc.maturity_tier", "").strip()
            if declared_tier_raw.isdigit() and 0 <= int(declared_tier_raw) <= 7:
                legacy_tier_map: Dict[int, Set[int]] = {
                    0: set(),
                    1: {2},
                    2: {2, 3},
                    3: {2, 3, 4},
                    4: {2, 3, 4, 5},
                    5: {2, 3, 4, 6},
                    6: {2, 3, 4, 6, 7},
                    7: {2, 3, 4, 6, 7},
                }
                declared_aspects = set(legacy_tier_map[int(declared_tier_raw)])
                self.aspect_metadata_warnings.append(
                    '[Deprecated Metadata] Đang dùng cc.maturity_tier (cũ); hãy chuyển sang cc.aspects dạng chuỗi (ví dụ "2,3,4,6") theo Khung 7 Cấp Nâng Cấp.'
                )

        self.build_aspects_declared: Optional[List[int]] = sorted(declared_aspects) if declared_aspects is not None else None

        if explicit_type in ("workflow", "skill") or self.is_subskill:
            self.is_virtual_employee = False
        else:
            self.is_virtual_employee = has_structural_agent_evidence

        scr_dir = self.skill_dir / "scripts"
        has_scripts = scr_dir.is_dir() and (any(scr_dir.rglob("*.py")) or any(scr_dir.rglob("*.sh")))
        has_connectors = (self.skill_dir / "CONNECTORS.md").is_file()
        wf_dir = self.skill_dir / "workflows"
        wf_py_files = (
            [
                p
                for p in wf_dir.rglob("*.py")
                if not any(part in ("__pycache__", ".pytest_cache", "tests") for part in p.parts)
                and not p.name.startswith("test_")
            ]
            if wf_dir.is_dir()
            else []
        )
        has_fixed_workflow_py = False
        has_multiagent_workflow_py = False
        for wf_py in wf_py_files:
            wf_txt = wf_py.read_text(encoding="utf-8", errors="ignore")
            is_multiagent_wf = bool(
                re.search(
                    r"\b(?:parallel|agent)\s*\(|\b(?:invoke_subagent|run_workflow|isolated-audit)\b|/(?:swarm|council)\b",
                    wf_txt,
                )
            )
            if is_multiagent_wf:
                has_multiagent_workflow_py = True
            else:
                has_fixed_workflow_py = True

        non_gotcha_body = _strip_gotchas_section(_strip_frontmatter(text))
        self.tool_signals = _detect_external_tool_signals(non_gotcha_body)
        has_scheduled_jd = _has_scheduled_wakeup_in_linked_jd(self.skill_dir, text)
        self.has_scheduled_jd = has_scheduled_jd
        has_orch_in_skill = bool(
            re.search(r"\b(invoke_subagent|run_workflow|isolated-audit)\b|parallel\(|/(?:swarm|council)\b", non_gotcha_body)
        )

        detected_set: Set[int] = set()
        if declared_aspects is not None and 1 in declared_aspects:
            detected_set.add(1)
        if not self.is_subskill and (
            (self.skill_dir / "AGENTS.md").is_file()
            or (self.skill_dir.parent.parent / "AGENTS.md").is_file()
            or self.is_virtual_employee
            or bool(re.search(r"Memory\.md|Index\.md", prose_only))
        ):
            detected_set.add(2)
        if has_skill_md:
            detected_set.add(3)
        if has_scripts or has_connectors or bool(self.tool_signals):
            detected_set.add(4)
        if explicit_type == "workflow" or has_fixed_workflow_py or has_scheduled_jd:
            detected_set.add(5)
        if not self.is_subskill and explicit_type not in ("workflow", "skill") and has_structural_agent_evidence:
            detected_set.add(6)
        if has_orch_in_skill or has_multiagent_workflow_py:
            detected_set.add(7)

        self.build_aspects_detected: List[int] = sorted(detected_set)

        self.aspect_mismatch_msgs: List[str] = []
        if explicit_type == "workflow" and has_office_gateway_tag:
            self.aspect_mismatch_msgs.append(
                "[Conflicting Workflow / Fake Agent] Khai báo cc.type=workflow nhưng SKILL.md vẫn mang khối <office_gateway>."
            )
        if explicit_type == "agent" and not has_structural_agent_evidence:
            self.aspect_mismatch_msgs.append(
                "[Fake Aspect 6 / Fake Agent] Khai báo cc.type=agent nhưng thiếu cấu trúc Văn phòng Sống (offices / JD.md / <office_gateway>)."
            )
        if declared_aspects is not None:
            if "cc.aspects" in self.cc_meta and 3 in detected_set and 3 not in declared_aspects:
                self.aspect_mismatch_msgs.append(
                    "[Undeclared Aspect 3] Khai báo cc.aspects thiếu Cấp 3 (SKILL.md luôn là mặt tiền Cấp 3)."
                )
            if 3 in declared_aspects and 3 not in detected_set:
                self.aspect_mismatch_msgs.append(
                    "[Fake Aspect 3] Khai báo Cấp 3 nhưng không tồn tại SKILL.md."
                )
            if 4 not in declared_aspects and (has_scripts or has_connectors or bool(self.tool_signals)):
                self.aspect_mismatch_msgs.append(
                    "[Undeclared Aspect 4] Khai báo thiếu Cấp 4 nhưng gói vẫn có scripts/, CONNECTORS.md hoặc lời gọi công cụ ngoài."
                )
            if 4 in declared_aspects and 4 not in detected_set:
                self.aspect_mismatch_msgs.append(
                    "[Fake Aspect 4] Khai báo Cấp 4 nhưng không có bằng chứng công cụ hoặc kịch bản thực thi (scripts/*.py|.sh, CONNECTORS.md hay lệnh công cụ ngoài)."
                )
            if "cc.aspects" in self.cc_meta:
                if 5 in detected_set and 5 not in declared_aspects:
                    self.aspect_mismatch_msgs.append(
                        "[Undeclared Aspect 5] Khai báo cc.aspects thiếu Cấp 5 nhưng phát hiện bằng chứng cấu trúc dây chuyền."
                    )
                if 6 in detected_set and 6 not in declared_aspects:
                    self.aspect_mismatch_msgs.append(
                        "[Undeclared Aspect 6] Khai báo cc.aspects thiếu Cấp 6 nhưng phát hiện cấu trúc AI Agent tự chủ."
                    )
                if 7 in detected_set and 7 not in declared_aspects:
                    self.aspect_mismatch_msgs.append(
                        "[Undeclared Aspect 7] Khai báo cc.aspects thiếu Cấp 7 nhưng phát hiện bằng chứng điều phối đa tác nhân."
                    )
            if 5 in declared_aspects and 5 not in detected_set:
                self.aspect_mismatch_msgs.append(
                    "[Fake Aspect 5] Khai báo Cấp 5 nhưng không có bằng chứng cấu trúc dây chuyền (cc.type=workflow, workflows/*.py cố định hay lịch chạy tự động trong JD.md)."
                )
            if 6 in declared_aspects and (self.is_subskill or explicit_type in ("workflow", "skill")):
                self.aspect_mismatch_msgs.append(
                    "[Conflicting Aspect 6] Khai báo Cấp 6 (AI Agent tự chủ) xung đột với subskill hoặc cc.type=workflow/skill."
                )
            elif 6 in declared_aspects and 6 not in detected_set:
                self.aspect_mismatch_msgs.append(
                    "[Fake Aspect 6] Khai báo Cấp 6 nhưng không có bằng chứng cấu trúc AI Agent tự chủ (offices / JD.md / <office_gateway>)."
                )
            if 7 in declared_aspects and 7 not in detected_set:
                self.aspect_mismatch_msgs.append(
                    "[Fake Aspect 7] Khai báo Cấp 7 nhưng không có bằng chứng điều phối đa tác nhân (invoke_subagent, run_workflow, parallel(, /swarm, isolated-audit, /council)."
                )
            if self.coordination_mode == "7B" and 6 not in declared_aspects:
                self.aspect_mismatch_msgs.append(
                    "[7B Requires Aspect 6] Phối hợp phòng ban '7B' (Swarm) bắt buộc phải đi kèm Cấp 6 (AI Agent tự chủ)."
                )
        self.tier_mismatch_msg: Optional[str] = self.aspect_mismatch_msgs[0] if self.aspect_mismatch_msgs else None

        self.is_aspect3_speak_only = (
            4 not in detected_set
            and 5 not in detected_set
            and 6 not in detected_set
            and 7 not in detected_set
            and not self.aspect_mismatch_msgs
        )
        self.is_aspect2_speak_only = self.is_aspect3_speak_only
        self.is_tier2_speak_only = self.is_aspect3_speak_only
        self.is_scripts_exempt = (
            4 not in detected_set
            and 5 not in detected_set
            and 6 not in detected_set
            and not self.aspect_mismatch_msgs
        )

        if 7 in detected_set:
            self.detected_tier = 7
        elif 6 in detected_set:
            self.detected_tier = 6
        elif 5 in detected_set:
            self.detected_tier = 5
        elif 4 in detected_set:
            self.detected_tier = 4
        else:
            self.detected_tier = 3

    def log_pass(self, msg: str):
        self.passes.append(msg)

    def log_warn(self, msg: str):
        self.warnings.append(msg)

    def log_err(self, msg: str):
        self.errors.append(msg)

    def _log_v5(self, msg: str, force_warn_only: bool = False):
        if self.strict_v5 and not force_warn_only:
            self.log_err(msg)
        else:
            self.log_warn(msg)

    def lint_all(self, quiet: bool = False) -> bool:
        if not quiet:
            print(f"\n{'='*70}")
            print(f"🔍 BẮT ĐẦU KIỂM TOÁN GÓI SKILL: {self.skill_dir.name}")
            print(f"📍 Đường dẫn: {self.skill_dir}")
            print(f"{'='*70}\n")

        if not self.skill_dir.exists() or not self.skill_dir.is_dir() or not (self.skill_dir / "SKILL.md").is_file():
            self.log_err(f"Thiếu tệp SKILL.md hoặc thư mục không hợp lệ: {self.skill_dir}")
            if not quiet:
                self.print_report()
            return False

        self.check_skill_md_exists()
        self.check_yaml_frontmatter()
        self.check_aaif_and_gotchas_standard()
        self.check_four_layer_anatomy()
        self.check_line_budget()
        self.check_xml_structure()
        self.check_relative_links()
        self.check_directory_depth()
        self.check_security_and_anti_patterns()
        self.check_cognitive_substance()
        self.check_connectors_and_portability()
        self.check_hardcoded_paths_and_portability()
        self.check_ssot_no_duplicate_roots()
        self.check_stn_description_and_utf8()
        self.check_office_gateway_v5()
        self.check_cron_self_healing_gate()
        self.check_cli_commands_and_scripts()
        self.check_six_aspects_hygiene()
        self.check_overfitting_and_benchmark_leakage()
        self.check_ssot_cross_project_boundary()
        self.check_changelog_standard()

        if not quiet:
            self.print_report()
        return len(self.errors) == 0

    def check_skill_md_exists(self):
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            self.log_err("Thiếu tệp tin bắt buộc: SKILL.md")
        else:
            self.log_pass("Tệp SKILL.md tồn tại.")

    def check_yaml_frontmatter(self):
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            return

        content = skill_file.read_text(encoding="utf-8", errors="ignore")
        fm_raw, name, desc, has_subskills = parse_yaml_frontmatter_fields(content)
        if fm_raw is None:
            self.log_err("SKILL.md thiếu khối YAML Frontmatter (--- ... ---) ở đầu tệp.")
            return

        fm_dict, yaml_err = validate_yaml_frontmatter_syntax(fm_raw)
        has_wtu = bool(
            (isinstance(fm_dict, dict) and "when_to_use" in fm_dict)
            or re.search(r"(?m)^when_to_use\s*:", fm_raw)
        )

        if not name or not re.match(r"^[a-zA-Z0-9_:-]+$", name):
            self.log_err("YAML Frontmatter thiếu trường 'name:' hoặc tên chứa ký tự không hợp lệ.")
        elif not re.match(r"^[a-z0-9:-]+$", name):
            self.log_warn(f"Tên skill '{name}' nên dùng chữ thường, dấu gạch nối (kebab-case) hoặc namespace dấu hai chấm (:).")
        else:
            self.log_pass(f"Tên skill hợp lệ: '{name}'")

        is_hub = _is_hub_skill(self.skill_dir, has_subskills)
        if not desc:
            if yaml_err:
                self.log_err(f"[YAML Syntax] Khối YAML Frontmatter không hợp lệ theo PyYAML: {yaml_err}")
            if has_wtu:
                self._log_v5("[Deprecated Field] YAML chứa 'when_to_use' (đã loại khỏi chuẩn v5.0 vì Antigravity không nạp vào <skills>; dồn tín hiệu vào description).")
            self.log_err("YAML Frontmatter thiếu trường 'description:'.")
            return

        analysis = analyze_description_quality(
            desc=desc,
            skill_name=self.skill_dir.name,
            is_hub=is_hub,
            has_when_to_use=has_wtu,
            yaml_error=yaml_err,
        )
        codes = {f["code"] for f in analysis["findings"]}
        if "SHORT_DESC" not in codes:
            self.log_pass("Mô tả 'description' đầy đủ độ dài ngữ nghĩa.")
        if "MISSING_NEGATIVE_TRIGGER" not in codes:
            self.log_pass("Description có Negative Triggers bảo vệ kích hoạt nhầm.")

        for finding in analysis["findings"]:
            code = finding["code"]
            if code == "OVER_STN_MAX":
                continue  # Đã xử lý riêng ở check_stn_description_and_utf8()
            sev = finding["severity"]
            msg = finding["message"]
            if sev == "ERROR":
                self.log_err(msg)
            elif sev == "WARN":
                self.log_warn(msg)
            elif sev == "V5_OR_VIRTUAL":
                if self.is_virtual_employee or self.strict_v5:
                    self.log_err(f"[Bảng chuẩn #2] {msg}")
                else:
                    self.log_warn(msg)
            elif sev == "V5":
                self._log_v5(msg)

    def check_aaif_and_gotchas_standard(self):
        """[v4.0/v5.0 AAIF Standard] Kiểm tra mục ## Gotchas thực chiến, trần 5-7 mục và tương thích AAIF."""
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            return
        content = skill_file.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"(?im)(##+\s*.*gotcha|gotcha\s+\d+|<anti_patterns_checklist>)", content):
            self.log_pass("[AAIF v4.0] SKILL.md có mục '## Gotchas' / Rào chắn điểm hay sai thực chiến.")
            g_heading = re.search(r"(?im)^(#{2,3})\s+(?:\d+\.\s*)?gotchas?\b.*$", content) or re.search(
                r"(?im)^(#{2,3})\s+.*gotcha.*$", content
            )
            if g_heading:
                g_level = len(g_heading.group(1))
                tail_lines = content[g_heading.end() :].splitlines()
                gotcha_items: List[str] = []
                for ln in tail_lines:
                    hm = re.match(r"^(#{1,3})\s+", ln)
                    if (hm and len(hm.group(1)) <= g_level) or re.match(r"^\s*</[a-zA-Z0-9_-]+>\s*$", ln):
                        break
                    if re.match(r"^\s*(?:\d+\.|[-*])\s+\S", ln):
                        gotcha_items.append(ln.strip())
                if len(gotcha_items) > 7:
                    self.log_warn(
                        f"[AAIF v4.0] Mục Gotchas có {len(gotcha_items)} mục (> 7); nên giữ 5–7 bẫy đặc thù và tách phần dư sang references/bay_loi.md."
                    )
        else:
            self._log_v5("[AAIF v4.0] Khuyến nghị bổ sung mục '## Gotchas' liệt kê các điểm hay sai thực tế.")

        if re.search(r"^metadata:\s*\n", content, re.MULTILINE) or re.search(r"^compatibility:\s*", content, re.MULTILINE):
            self.log_pass("[AAIF v4.0] YAML Frontmatter tương thích chuẩn mở quốc tế AAIF (agentskills.io).")

    def check_line_budget(self):
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            return

        line_count = len(skill_file.read_text(encoding="utf-8", errors="ignore").splitlines())
        if self.is_virtual_employee:
            warn_at, err_at, kind = RECEPTION_WARN_LINES, RECEPTION_ERROR_LINES, "tệp lễ tân nhân sự ảo"
        else:
            warn_at, err_at, kind = LIBRARY_WARN_LINES, LIBRARY_ERROR_LINES, "kỹ năng thư viện"

        has_explicit_aspects = "cc.aspects" in self.cc_meta
        strict_library_over = (
            self.strict_v5 and (not self.is_virtual_employee) and has_explicit_aspects and line_count > LIBRARY_WARN_LINES
        )
        if line_count > err_at or (self.strict_v5 and self.is_virtual_employee and line_count > RECEPTION_WARN_LINES) or strict_library_over:
            limit_lbl = warn_at if (self.strict_v5 and (self.is_virtual_employee or has_explicit_aspects)) else err_at
            self.log_err(f"[Bảng chuẩn #1] SKILL.md ({kind}) có {line_count} dòng, vượt ngưỡng v5.0 ({limit_lbl} dòng).")
        elif line_count > warn_at:
            self.log_warn(f"[Bảng chuẩn #1] SKILL.md ({kind}) có {line_count} dòng, nên gọn dưới {warn_at} dòng.")
        else:
            self.log_pass(f"Ngân sách dòng SKILL.md ({kind}): {line_count} dòng (≤ {warn_at} dòng).")

    def check_xml_structure(self):
        """Kiểm tra cấu trúc thẻ XML tường minh trong SKILL.md."""
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            return
        content = skill_file.read_text(encoding="utf-8", errors="ignore")
        if self.is_virtual_employee:
            missing = [t for t in ["<identity>", "<trigger_routing>"] if t not in content]
            if missing:
                self.log_err(f"[Bảng chuẩn #2] Tệp lễ tân nhân sự ảo thiếu khối bắt buộc: {', '.join(missing)}.")
            else:
                self.log_pass("Tệp lễ tân nhân sự ảo có đủ khối <identity> và <trigger_routing>.")
            return
        xml_tags = ["<identity>", "<trigger_routing>", "<operational_modes>", "<operating_rules>"]
        found_tags = [t for t in xml_tags if t in content]
        if len(found_tags) >= 2:
            self.log_pass(f"SKILL.md có sử dụng các thẻ XML cấu trúc tường minh ({', '.join(found_tags)}).")
        else:
            self._log_v5("Cần sử dụng >= 2 thẻ XML (<identity>, <trigger_routing>, <operational_modes>...) để phân rã logic tường minh.")

    def check_relative_links(self):
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            return
        content = skill_file.read_text(encoding="utf-8", errors="ignore")
        clean_content = _strip_code_spans(content)
        links = re.findall(r"\[.*?\]\((?!http|file:\/\/|mailto:|#)(.*?)\)", clean_content)

        checked = 0
        broken = 0
        for link in links:
            clean_link = link.split("#")[0].strip()
            if not clean_link:
                continue
            target_path = (self.skill_dir / clean_link).resolve()
            checked += 1
            if not target_path.exists():
                self.log_err(f"Gãy liên kết tương đối (Broken Link): '{link}' trỏ tới tệp không tồn tại.")
                broken += 1

        if checked > 0 and broken == 0:
            self.log_pass(f"Tất cả {checked} liên kết nội bộ trong SKILL.md đều hợp lệ.")

    def check_directory_depth(self):
        ref_dir = self.skill_dir / "references"
        if ref_dir.exists():
            for root, _, _ in os.walk(ref_dir):
                rel_path = Path(root).relative_to(ref_dir)
                if len(rel_path.parts) > 1:
                    self._log_v5(f"Vi phạm 1-Level Depth: Thư mục con lồng nhau quá sâu: references/{rel_path}")

        # v5.0: subskills/ không được lồng thêm subskills/ (depth <= 1)
        sub_dir = self.skill_dir / "subskills"
        if sub_dir.exists():
            nested = []
            for p in sub_dir.iterdir():
                if p.is_dir() and (p / "subskills").exists():
                    nested.append(p.name)
            if nested:
                self._log_v5(f"[v5.0 Depth=1] Thư mục subskills/ lồng đa tầng sai quy chuẩn tại: {', '.join(nested)}")
            else:
                self.log_pass("[v5.0 Depth=1] Cấu trúc subskills/ phẳng 1 cấp hợp lệ.")

    def check_security_and_anti_patterns(self):
        sensitive_patterns = [
            (r"(sk-[a-zA-Z0-9]{20,})", "Lộ OpenAI API Key tiềm ẩn"),
            (r"(ghp_[a-zA-Z0-9]{20,})", "Lộ GitHub Token tiềm ẩn"),
            (r"(lin_api_[a-zA-Z0-9]{15,})", "Lộ Linear API Key tiềm ẩn"),
            (r"(sbp_[a-zA-Z0-9]{20,})", "Lộ Supabase PAT tiềm ẩn"),
            (r"(AQ\.[a-zA-Z0-9_-]{20,})", "Lộ Google API Key tiềm ẩn"),
            (r"(api[_-]?key\s*=\s*['\"][a-zA-Z0-9]{15,}['\"])", "Hardcode API Key trong mã nguồn/tài liệu"),
        ]
        skip_parts = {"__pycache__", ".pytest_cache", "node_modules", ".git"}
        for root, _, files in os.walk(self.skill_dir):
            if any(part in skip_parts for part in Path(root).parts):
                continue
            for f in files:
                if f.endswith((".md", ".py", ".json", ".sh")):
                    file_path = Path(root) / f
                    text = file_path.read_text(encoding="utf-8", errors="ignore")
                    for pat, desc in sensitive_patterns:
                        if re.search(pat, text, re.IGNORECASE):
                            self.log_err(f"Bảo mật: {desc} tại {file_path.name}")

    def check_cognitive_substance(self):
        guidelines_file = self.skill_dir / "references" / "01_domain_guidelines.md"
        if guidelines_file.exists():
            content = guidelines_file.read_text(encoding="utf-8", errors="ignore")
            boilerplate_markers = [
                "Tuân thủ Chuẩn Mực: Mọi thao tác phải bám sát",
                "Kiểm soát Sai số: Với các bài toán có tính toán",
                "Bảo tồn Dữ liệu: Không tự ý thay đổi dữ liệu gốc",
                "Pha 1 & 2: Phân Tích & Chuẩn Bị\n- Đọc kỹ yêu cầu ban đầu",
            ]
            found_boilerplate = [m for m in boilerplate_markers if m in content]
            if found_boilerplate:
                self.log_warn(f"Phát hiện Heuristic Boilerplate sáo rỗng trong '01_domain_guidelines.md' ({len(found_boilerplate)} mẫu).")
            elif "<!-- Hướng dẫn nghiệp vụ chuyên sâu cần được LLM bổ sung" in content:
                self.log_warn("Tài liệu '01_domain_guidelines.md' đang ở dạng phác thảo sơ bộ.")
            else:
                self.log_pass("Tài liệu '01_domain_guidelines.md' có nội dung nghiệp vụ thực chất.")

        skill_file = self.skill_dir / "SKILL.md"
        if skill_file.exists():
            skill_text = skill_file.read_text(encoding="utf-8", errors="ignore")
            if "BẢN PHÁC THẢO CHƯA ĐƯỢC LLM TÔI LUYỆN HOÀN TOÀN" in skill_text:
                self.log_warn("Gói đang mang nhãn DRAFT_DEGRADED.")

    def check_connectors_and_portability(self):
        has_placeholders = False
        placeholder_samples: List[str] = []
        for root, _, files in os.walk(self.skill_dir):
            rel_root = Path(root).relative_to(self.skill_dir)
            if any(part in ("templates", "examples", "skill-creator") for part in rel_root.parts):
                continue
            for f in files:
                if f.endswith((".md", ".json")):
                    text = (Path(root) / f).read_text(encoding="utf-8", errors="ignore")
                    matches = re.findall(r"~~([a-zA-Z][a-zA-Z0-9_ -]{1,30})", text)
                    if matches:
                        has_placeholders = True
                        placeholder_samples.extend(matches[:3])

        connectors_file = self.skill_dir / "CONNECTORS.md"
        if has_placeholders:
            if not connectors_file.exists():
                self.log_warn(f"Phát hiện placeholder '~~{placeholder_samples[0]}' nhưng thiếu tệp 'CONNECTORS.md'.")
            else:
                self.log_pass("Có sử dụng tầng trừu tượng công cụ '~~' và đã khai báo 'CONNECTORS.md'.")
        elif connectors_file.exists():
            self.log_pass("Tệp CONNECTORS.md tồn tại.")

        skill_file = self.skill_dir / "SKILL.md"
        if skill_file.exists() and "argument-hint:" in skill_file.read_text(encoding="utf-8", errors="ignore"):
            self.log_pass("YAML Frontmatter có khai báo 'argument-hint'.")

    def check_hardcoded_paths_and_portability(self):
        scripts_dir = self.skill_dir / "scripts"
        has_scripts = scripts_dir.exists() and any(scripts_dir.rglob("*.py"))

        skill_file = self.skill_dir / "SKILL.md"
        if skill_file.exists():
            skill_text = skill_file.read_text(encoding="utf-8", errors="ignore")
            hardcoded_cli = re.findall(r"```(?:bash|sh|cmd|powershell)\n[^`]*?((?<![a-zA-Z0-9_])[a-zA-Z]:[\\/][^\s\n]+)[^`]*?```", skill_text, re.DOTALL)
            if hardcoded_cli:
                self._log_v5(
                    f"SKILL.md chứa đường dẫn máy cá nhân trong khối lệnh CLI: '{hardcoded_cli[0]}'. Nên dùng đường dẫn tương đối.",
                    force_warn_only=False,
                )
            else:
                self.log_pass("Khối lệnh CLI trong SKILL.md sử dụng đường dẫn tương đối khả chuyển.")

            # v5.0: SKILL.md cấm đường dẫn tuyệt đối workspace/máy cá nhân kể cả trong backtick/code span
            if self.strict_v5:
                abs_in_text = re.findall(
                    r"(file:///[a-zA-Z]:[/\\][^\s)\"'>`]+|[A-Za-z]:[/\\](?:workspace_root|Users[/\\]user)[^\s)\"'>`]*)",
                    skill_text,
                    re.IGNORECASE,
                )
                if abs_in_text:
                    self.log_err(f"[v5.0 Blank Package] SKILL.md chứa đường dẫn tuyệt đối nội bộ '{abs_in_text[0]}'. Phải dùng 100% đường dẫn tương đối.")
                else:
                    self.log_pass("[v5.0 Blank Package] SKILL.md sạch 100% đường dẫn tuyệt đối cá nhân.")

        if not has_scripts and not (self.skill_dir / "workflows").is_dir():
            sub_dir = self.skill_dir / "subskills"
            has_sub_scr = sub_dir.is_dir() and any(
                s.name != "skill-creator" and (s / "scripts").is_dir() and any((s / "scripts").rglob("*.py"))
                for s in sub_dir.iterdir()
                if s.is_dir()
            )
            if not has_sub_scr:
                return

        hardcoded_errors = []
        graceful_fallbacks = []
        if has_scripts:
            bundled_modules = [item.name for item in scripts_dir.iterdir() if item.is_dir() and (item / "__init__.py").exists()]
            if bundled_modules:
                self.log_pass(f"Phát hiện {len(bundled_modules)} module phụ trợ tự bao đóng trong scripts/: {', '.join(bundled_modules)}")

        scan_py_roots: List[Path] = []
        if scripts_dir.is_dir():
            scan_py_roots.append(scripts_dir)
        if (self.skill_dir / "workflows").is_dir():
            scan_py_roots.append(self.skill_dir / "workflows")
        sub_dir = self.skill_dir / "subskills"
        if sub_dir.is_dir():
            for sub in sorted(sub_dir.iterdir()):
                if not sub.is_dir() or sub.name == "skill-creator" or (sub / "UPSTREAM_VENDOR").is_file():
                    continue
                if (sub / "scripts").is_dir():
                    scan_py_roots.append(sub / "scripts")
                if (sub / "workflows").is_dir():
                    scan_py_roots.append(sub / "workflows")

        for sroot in scan_py_roots:
            for py_file in sroot.rglob("*.py"):
                if any(p in py_file.parts for p in ("__pycache__", ".pytest_cache", "tests")):
                    continue
                text = py_file.read_text(encoding="utf-8", errors="ignore")
                abs_matches = re.findall(r"['\"]([a-zA-Z]:[\\/][^'\"]+)['\"]", text)
                posix_home = re.findall(r"['\"](\/(?:Users|home|root)\/[^'\"]+)['\"]", text)
                all_abs = abs_matches + posix_home
                if all_abs:
                    has_local_guard = (
                        "LOCAL_ENGINE" in text
                        or ("Path(__file__)" in text and "parent" in text and ("is_dir()" in text or "exists()" in text))
                    )
                    rel_lbl = py_file.relative_to(self.skill_dir).as_posix()
                    if has_local_guard:
                        graceful_fallbacks.append((rel_lbl, all_abs[0]))
                    else:
                        hardcoded_errors.append((rel_lbl, all_abs[0]))

        if hardcoded_errors:
            for fname, p in hardcoded_errors:
                self.log_err(f"Cạm bẫy 10 (Mất khả chuyển): Tệp {fname} hardcode đường dẫn máy cá nhân '{p}' không có fallback tự bao đóng.")
        elif graceful_fallbacks:
            self.log_pass(f"Các script ({', '.join(f[0] for f in graceful_fallbacks)}) có Fallback Import Hierarchy ưu tiên gói local.")
        else:
            self.log_pass("Mã nguồn scripts/ và workflows/ 100% Path-Agnostic.")

        evals_dir = self.skill_dir / "evals"
        if evals_dir.is_dir():
            eval_abs_pat = re.compile(
                r"(?:(?<![A-Za-z0-9_])[A-Za-z]:(?:\\\\|\\|/)[^\"'\s]+|/(?:Users|home|root)/[^\"'\s]+)",
                re.IGNORECASE,
            )
            eval_hits: List[str] = []
            for ej in sorted(evals_dir.glob("*.json")):
                ej_txt = ej.read_text(encoding="utf-8", errors="ignore")
                m_ej = eval_abs_pat.search(ej_txt)
                if m_ej:
                    eval_hits.append(f"{ej.name} ({m_ej.group(0)[:60]})")
            if eval_hits:
                self._log_v5(
                    f"[Portability Gate] Phát hiện đường dẫn tuyệt đối cá nhân/máy cục bộ trong evals/*.json: {', '.join(eval_hits)}. Hãy dùng đường dẫn tương đối."
                )
            else:
                self.log_pass("[Portability Gate] Các tệp evals/*.json sạch đường dẫn cá nhân/tuyệt đối.")

    def check_ssot_no_duplicate_roots(self):
        """[v5.0 SSOT + Sóng 0] Phát hiện bản sao trái phép ngoài SSOT (miễn trừ vỏ lễ tân khớp SHA-256) và xung đột hai kho."""
        ws_root = _find_cc_workspace_root(self.skill_dir)
        if ws_root is not None:
            in_vault = (ws_root / "shared_skills" / self.skill_dir.name / "SKILL.md").is_file()
            in_legacy = (ws_root / ".agents" / "skills" / self.skill_dir.name / "SKILL.md").is_file()
            if in_vault and in_legacy:
                self._log_v5(
                    f"[SSOT v5.0] Xung đột hai kho nội bộ: '{self.skill_dir.name}' tồn tại đồng thời tại .agents/skills/ và shared_skills/."
                )

        try:
            script_dir = Path(__file__).resolve().parent
            if str(script_dir) not in sys.path:
                sys.path.insert(0, str(script_dir))
            raise ImportError('adapter verifier not bundled')
        except Exception:
            is_verified_adapter = None

        home = Path.home()
        legacy_roots = [
            home / ".gemini" / "config" / "skills",
            home / ".gemini" / "antigravity" / ".agents" / "skills",
            home / ".gemini" / "antigravity" / "skills",
            home / ".agents" / "skills",
            home / ".gemini" / "skills",
            home / ".gemini" / "antigravity-cli" / "skills",
            home / ".claude" / "skills",
            home / ".codex" / "skills",
        ]
        dups = []
        broken_links = []
        for root in legacy_roots:
            cand = root / self.skill_dir.name
            if os.path.lexists(cand) and not cand.exists():
                broken_links.append(str(cand))
            elif cand.exists() and cand.resolve() != self.skill_dir.resolve():
                if is_verified_adapter is not None and is_verified_adapter(
                    cand,
                    self.skill_dir.name,
                    registry_path=self.adapter_registry,
                    cc_root=ws_root,
                ):
                    continue
                dups.append(str(cand))
        if broken_links:
            self._log_v5(f"[SSOT v5.0] Phát hiện symlink/junction gãy ngoài SSOT: {', '.join(broken_links)}")
        if dups:
            self._log_v5(f"[SSOT v5.0] Phát hiện bản sao trùng tại gốc ngoài SSOT: {', '.join(dups)}")
        if not dups and not broken_links:
            self.log_pass("[SSOT v5.0] Không có bản sao lậu hoặc symlink gãy ở các gốc cấu hình ngoài SSOT.")

    # Alias giữ tương thích ngược cho caller cũ
    check_global_mirror_sync = check_ssot_no_duplicate_roots

    def check_stn_description_and_utf8(self):
        """[A.S.G.A. + v5.0] Kiểm tra S.T.N. <= 180/200 chars và độ sạch UTF-8 (0 BOM, 0 mojibake)."""
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            return

        # 1. UTF-8 & mojibake scan trên SKILL.md + references/*.md
        files_to_scan = [skill_file]
        ref_dir = self.skill_dir / "references"
        if ref_dir.exists():
            files_to_scan.extend(sorted(ref_dir.glob("*.md")))

        utf8_ok = True
        for f in files_to_scan:
            raw = f.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                self.log_err(f"[UTF-8 Gate] Tệp {f.name} chứa UTF-8 BOM (cấm tuyệt đối).")
                utf8_ok = False
                raw = raw[3:]
            try:
                txt = raw.decode("utf-8")
            except UnicodeDecodeError as e:
                self.log_err(f"[UTF-8 Gate] Lỗi mã hóa UTF-8 tại {f.name}: {e}")
                utf8_ok = False
                continue
            for mk in MOJIBAKE_MARKERS:
                if mk in txt:
                    self.log_err(f"[UTF-8 Gate] Phát hiện lỗi mojibake {repr(mk)} tại {f.name}.")
                    utf8_ok = False
                    break
        if utf8_ok:
            self.log_pass("[UTF-8 Gate] Sạch 100% UTF-8 (0 BOM, 0 mojibake).")

        # 2. S.T.N. description length
        content = skill_file.read_text(encoding="utf-8", errors="ignore")
        _, _, desc, has_subskills = parse_yaml_frontmatter_fields(content)
        is_hub = _is_hub_skill(self.skill_dir, has_subskills)
        max_len = STN_MAX_HUB if is_hub else STN_MAX_DEFAULT
        if len(desc) > max_len:
            msg = f"[S.T.N. Budget] YAML description dài {len(desc)} ký tự > ngưỡng {max_len} ({'Hub' if is_hub else 'Standard'})."
            if self.strict_stn:
                self.log_err(msg)
            else:
                self.log_warn(msg)
        else:
            self.log_pass(f"[S.T.N. Budget] Description gọn {len(desc)}/{max_len} ký tự.")

    def check_office_gateway_v5(self):
        """[v5.0 Two-Contract] Kiểm tra khối <office_gateway> đối với mọi AI Agent."""
        if not self.is_virtual_employee:
            return
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.exists():
            return
        content = skill_file.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"<office_gateway>(.*?)</office_gateway>", content, re.DOTALL)
        if not m:
            self._log_v5("[v5.0 Gateway] AI Agent SKILL.md thiếu khối <office_gateway> trỏ tới Văn phòng Sống 5 hồ sơ.")
            return

        gw_block = m.group(1)
        required_targets = ["JD.md", "handoff.md", "Memory.md", "ToDo.md", "reports/"]
        missing = [t for t in required_targets if t not in gw_block]
        if missing:
            self._log_v5(f"[v5.0 Gateway] Khối <office_gateway> thiếu liên kết tới: {', '.join(missing)}")
            return

        abs_links = re.findall(r"\[.*?\]\((file:///[^)]+|[A-Za-z]:[/\\][^)]+)\)", gw_block)
        if abs_links:
            self._log_v5(f"[v5.0 Gateway] Khối <office_gateway> bắt buộc dùng đường dẫn tương đối, phát hiện: {abs_links[0]}")
            return

        links = re.findall(r"\[.*?\]\((?!http)(.*?)\)", gw_block)
        broken = [lk for lk in links if not (self.skill_dir / lk.split("#")[0].strip()).resolve().exists()]
        if broken:
            self.log_err(f"[v5.0 Gateway] Liên kết trong <office_gateway> không tồn tại trên đĩa: {', '.join(broken)}")
        else:
            self.log_pass("[v5.0 Gateway] Đủ khối <office_gateway> 100% tương đối trỏ đúng 5 hồ sơ Văn phòng Sống.")
            for lk in links:
                clean_lk = lk.split("#")[0].strip()
                if clean_lk.endswith("ToDo.md"):
                    todo_file = (self.skill_dir / clean_lk).resolve()
                    if todo_file.is_file():
                        todo_txt = todo_file.read_text(encoding="utf-8", errors="ignore")
                        if re.search(r"(?:^|\W)/taskos(?:\W|$)|task_registry\.db\.enc", todo_txt):
                            self.log_pass("[v5.0 Gateway] ToDo.md là pointer đọc-chỉ trỏ /taskos (hợp lệ 100%).")

    def check_cron_self_healing_gate(self):
        """[09_specialized_skill_pack_gates] Kiểm tra nhẹ từ khóa tự phục hồi cho Agent có lịch định kỳ trong JD.md."""
        if not self.has_scheduled_jd:
            return
        skill_file = self.skill_dir / "SKILL.md"
        if not skill_file.is_file():
            return
        skill_text = skill_file.read_text(encoding="utf-8", errors="ignore")
        combined_parts = [skill_text]
        gw_match = re.search(r"<office_gateway>(.*?)</office_gateway>", skill_text, re.DOTALL)
        search_zone = gw_match.group(1) if gw_match else _strip_code_spans(skill_text)
        for raw_link in re.findall(r"\[[^\]]*\]\(([^)]*JD\.md(?:#[^)]*)?)\)", search_zone):
            clean_link = raw_link.split("#")[0].strip()
            if not clean_link or clean_link.startswith(("http://", "https://", "file:///")):
                continue
            jd_path = (self.skill_dir / clean_link).resolve()
            if jd_path.is_file():
                combined_parts.append(jd_path.read_text(encoding="utf-8", errors="ignore"))
        corpus = "\n".join(combined_parts).lower()
        checks = [
            ("điều tra/rủi ro", r"/audit|điều tra|lỗi|sự cố|checkpoint|kill_switch|rủi ro|tự phục hồi"),
            ("dừng an toàn/leo thang", r"/plan|/cook|must_escalate|dừng|leo thang|/notify|chốt chặn|giới hạn|tạm ngưng"),
            ("ghi nhận văn phòng", r"reports/|handoff\.md|memory\.md|văn phòng"),
        ]
        missing = [label for label, pat in checks if not re.search(pat, corpus)]
        if missing:
            self.log_warn(
                f"[Cron Self-Healing Gate] Agent chạy định kỳ thiếu từ khóa tự phục hồi ({', '.join(missing)}) theo references/09_specialized_skill_pack_gates.md."
            )
        else:
            self.log_pass("[Cron Self-Healing Gate] Agent chạy định kỳ có đủ tín hiệu điều tra sự cố, dừng an toàn và ghi nhận văn phòng.")

    def check_cli_commands_and_scripts(self):
        """[v5.0 Static CLI Gate] Kiểm tra lệnh Python trong SKILL.md và phân tích tĩnh AST scripts/*.py."""
        workspace_root = _find_cc_workspace_root(self.skill_dir) or self.skill_dir

        # 1. Kiểm tra đường dẫn script Python trong các lệnh mẫu của SKILL.md
        skill_file = self.skill_dir / "SKILL.md"
        checked_cmds: List[str] = []
        broken_cmds = 0
        skill_rel_cmds = 0
        if skill_file.exists():
            skill_text = skill_file.read_text(encoding="utf-8", errors="ignore")
            raw_cmds = re.findall(r"python(?:3)?\s+([\.a-zA-Z0-9_\\/:-]+\.py)", skill_text)
            seen_cmds: set[str] = set()
            for cmd_path in raw_cmds:
                if any(ch in cmd_path for ch in ("<", ">", "*", "{", "}")):
                    continue
                if "/" not in cmd_path and "\\" not in cmd_path:
                    continue
                if cmd_path in seen_cmds:
                    continue
                seen_cmds.add(cmd_path)
                checked_cmds.append(cmd_path)
                norm_cmd = re.sub(r"^\./", "", cmd_path.replace("\\", "/"))
                matched_standalone = False
                for pref in (
                    f".agents/skills/{self.skill_dir.name}/",
                    f"skills/{self.skill_dir.name}/",
                    f"shared_skills/{self.skill_dir.name}/",
                ):
                    if norm_cmd.startswith(pref) and (self.skill_dir / norm_cmd[len(pref):]).is_file():
                        matched_standalone = True
                        break
                if (workspace_root / cmd_path).is_file() or matched_standalone:
                    continue
                elif (self.skill_dir / cmd_path).is_file():
                    skill_rel_cmds += 1
                    self.log_warn(
                        f"[CLI Path] Lệnh mẫu trong SKILL.md dùng đường dẫn tương đối theo thư mục skill ('{cmd_path}'), dễ lỗi nếu chạy từ gốc workspace."
                    )
                else:
                    broken_cmds += 1
                    self.log_err(f"[CLI Broken] Lệnh mẫu trong SKILL.md trỏ tới script không tồn tại: '{cmd_path}'.")

            if checked_cmds and broken_cmds == 0 and skill_rel_cmds == 0:
                self.log_pass(f"[CLI Path] Tất cả {len(checked_cmds)} lệnh Python mẫu trong SKILL.md đều tồn tại từ gốc workspace.")

        # 2. Phân tích tĩnh AST trên scripts/*.py và subskills/*/scripts/*.py (cô lập upstream skill-creator)
        scripts_dir = self.skill_dir / "scripts"
        scan_dirs: List[Path] = []
        if scripts_dir.is_dir():
            scan_dirs.append(scripts_dir)
        sub_root = self.skill_dir / "subskills"
        if sub_root.is_dir():
            for sub in sorted(sub_root.iterdir()):
                if not sub.is_dir():
                    continue
                if sub.name == "skill-creator" or (sub / "UPSTREAM_VENDOR").is_file():
                    continue
                sub_sm = sub / "SKILL.md"
                if sub_sm.is_file():
                    sub_fm, _, _, _ = parse_yaml_frontmatter_fields(sub_sm.read_text(encoding="utf-8", errors="ignore"))
                    if _parse_cc_metadata(sub_fm).get("cc.vendor_upstream", "").lower() == "true":
                        continue
                sub_scripts = sub / "scripts"
                if sub_scripts.is_dir():
                    scan_dirs.append(sub_scripts)

        total_scripts = 0
        syntax_errors = 0
        interactive_inputs = 0
        argparse_cli_count = 0
        json_flag_count = 0
        dry_run_flag_count = 0

        for sdir in scan_dirs:
            for py_file in sorted(sdir.rglob("*.py")):
                if any(part in ("__pycache__", ".pytest_cache", "tests") for part in py_file.parts):
                    continue
                if py_file.name.startswith("test_"):
                    continue
                total_scripts += 1
                rel_py = py_file.relative_to(self.skill_dir).as_posix()
                text = py_file.read_text(encoding="utf-8", errors="ignore")
                try:
                    tree = ast.parse(text, filename=str(py_file))
                except SyntaxError as exc:
                    syntax_errors += 1
                    self.log_err(f"[CLI Syntax] Lỗi cú pháp Python tại {rel_py} dòng {exc.lineno}: {exc.msg}")
                    continue

                has_json_arg = False
                has_dry_run_arg = False
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Name) and node.func.id == "input":
                            interactive_inputs += 1
                            self._log_v5(
                                f"[Non-Interactive CLI] Phát hiện lời gọi tương tác input() tại {rel_py} dòng {node.lineno}."
                            )
                        func_attr = node.func.attr if isinstance(node.func, ast.Attribute) else None
                        func_name = node.func.id if isinstance(node.func, ast.Name) else None
                        if func_attr == "add_argument" or func_name == "add_argument":
                            for arg_node in node.args:
                                if isinstance(arg_node, ast.Constant) and isinstance(arg_node.value, str):
                                    if arg_node.value == "--json":
                                        has_json_arg = True
                                    elif arg_node.value == "--dry-run":
                                        has_dry_run_arg = True

                has_argparse = bool(re.search(r"\b(argparse|click|typer)\b", text))
                if has_argparse:
                    argparse_cli_count += 1
                if has_json_arg:
                    json_flag_count += 1
                if has_dry_run_arg:
                    dry_run_flag_count += 1
                has_main_guard = bool(re.search(r"""(?m)^if\s+__name__\s*==\s*["']__main__["']\s*:""", text))
                if has_main_guard:
                    if not has_argparse:
                        self.log_warn(f"[CLI Interface] {rel_py} có __main__ nhưng chưa dùng argparse.")
                    if not has_json_arg:
                        self.log_warn(f"[CLI Interface] {rel_py} có __main__ nhưng chưa hỗ trợ cờ --json.")

        def _is_excluded_test_path(p: Path) -> bool:
            try:
                rel_parts = p.relative_to(self.skill_dir).parts
            except ValueError:
                rel_parts = p.parts
            if any(part in ("__pycache__", ".pytest_cache", "skill-creator") for part in rel_parts):
                return True
            for idx in range(len(rel_parts)):
                cand_dir = self.skill_dir.joinpath(*rel_parts[: idx + 1])
                if cand_dir.is_dir() and (cand_dir / "UPSTREAM_VENDOR").is_file():
                    return True
            return False

        local_test_files = len(
            [p for p in self.skill_dir.rglob("test_*.py") if not _is_excluded_test_path(p)]
        )
        skill_scripts_test_files = (
            len([p for p in scripts_dir.rglob("test_*.py") if "__pycache__" not in p.parts])
            if scripts_dir.is_dir()
            else 0
        )
        self.cli_telemetry = {
            "cli_commands_checked": len(checked_cmds),
            "cli_commands_broken": broken_cmds,
            "cli_commands_skill_rel_only": skill_rel_cmds,
            "total_scripts": total_scripts,
            "syntax_errors": syntax_errors,
            "interactive_inputs": interactive_inputs,
            "argparse_cli_count": argparse_cli_count,
            "json_flag_count": json_flag_count,
            "dry_run_flag_count": dry_run_flag_count,
            "skill_scripts_test_files": skill_scripts_test_files,
            "local_test_files": local_test_files,
        }

        if total_scripts > 0:
            if local_test_files == 0:
                self.log_warn("[Cổng 6] Gói có scripts/ nhưng chưa có bộ smoke test (test_*.py) đi kèm gói.")
            if syntax_errors == 0 and interactive_inputs == 0:
                self.log_pass(
                    f"[CLI Static] Quét {total_scripts} script(s): 0 lỗi cú pháp, 0 input(), "
                    f"{argparse_cli_count} CLI parser, {local_test_files} tệp test đi kèm."
                )

        # 3. Kiểm tra cú pháp workflows/*.py (cho phép top-level await) và cảnh báo sys.executable thiếu shutil.which("python")
        wf_dirs: List[Path] = []
        if (self.skill_dir / "workflows").is_dir():
            wf_dirs.append(self.skill_dir / "workflows")
        if sub_root.is_dir():
            for sub in sorted(sub_root.iterdir()):
                if sub.is_dir() and sub.name != "skill-creator" and (sub / "workflows").is_dir():
                    wf_dirs.append(sub / "workflows")
        wf_checked = 0
        for wdir in wf_dirs:
            for wf_py in sorted(wdir.glob("*.py")):
                wf_checked += 1
                rel_wf = wf_py.relative_to(self.skill_dir).as_posix()
                wf_txt = wf_py.read_text(encoding="utf-8", errors="ignore")
                try:
                    compile(wf_txt, str(wf_py), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                    wf_tree = compile(wf_txt, str(wf_py), "exec", flags=ast.PyCF_ONLY_AST | ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                except SyntaxError as exc:
                    wf_tree = None
                    self.log_err(f"[Workflow Syntax] Lỗi cú pháp tại {rel_wf} dòng {exc.lineno}: {exc.msg}")
                if wf_tree is not None:
                    harness = _analyze_workflow_harness(wf_txt, wf_tree)
                    if harness["agent_calls"] > 0:
                        if harness["hardcoded_prompt_chars"] >= 400 and not harness["has_skill_md_ref"]:
                            self._log_v5(
                                f"[Workflow Harness] {rel_wf} gọi agent() với {harness['hardcoded_prompt_chars']} ký tự prompt viết cứng "
                                "nhưng không tham chiếu SKILL.md của kỹ năng gốc (nguy cơ đứt nối kho tri thức SSOT)."
                            )
                        elif harness["hardcoded_prompt_chars"] >= 2000:
                            self.log_warn(
                                f"[Workflow Prompt Bloat] {rel_wf} nhúng {harness['hardcoded_prompt_chars']} ký tự prompt tĩnh trong Python; "
                                "nên đẩy quy tắc về references/*.md để giữ SSOT."
                            )
                if "sys.executable" in wf_txt and 'shutil.which("python")' not in wf_txt and "shutil.which('python')" not in wf_txt:
                    self.log_warn(f"[Workflow Runtime] {rel_wf} dùng sys.executable nhưng chưa ưu tiên shutil.which('python').")
        if wf_checked > 0:
            self.log_pass(f"[Workflow Static] Kiểm tra {wf_checked} tệp workflows/*.py.")

    def check_six_aspects_hygiene(self):
        """[6-Aspects 0-Token] Kiểm tra Khía cạnh phi tuyến tính, chuẩn AAIF cc.aspects, AGENTS.md <= 8 KB, tài liệu mồ côi và quá tải > 10 công cụ."""
        for err_msg in self.aspect_syntax_errors:
            self.log_err(err_msg)
        for warn_msg in self.aspect_metadata_warnings:
            self.log_warn(warn_msg)
        for strict_warn_msg in self.aspect_metadata_strict_warnings:
            self._log_v5(strict_warn_msg)
        for mm_msg in self.aspect_mismatch_msgs:
            self._log_v5(mm_msg)

        agents_md = self.skill_dir / "AGENTS.md"
        if agents_md.is_file():
            b_rep = check_agents_md_budget(agents_md)
            if not b_rep["passed"]:
                for e in b_rep["errors"]:
                    self._log_v5(f"[Rule Budget] {e}")
            else:
                self.log_pass(f"[Rule Budget] AGENTS.md gọn {b_rep['size_bytes']}/{b_rep['max_bytes']} bytes.")

        ref_dir = self.skill_dir / "references"
        if ref_dir.is_dir():
            ref_files = sorted(ref_dir.glob("*.md"))
            sub_dir = self.skill_dir / "subskills"
            orphans: List[str] = []
            for rf in ref_files:
                other_parts = [
                    p.read_text(encoding="utf-8", errors="ignore")
                    for p in [self.skill_dir / "SKILL.md", *[x for x in ref_files if x != rf]]
                    if p.is_file()
                ]
                if sub_dir.is_dir():
                    for sub in sub_dir.iterdir():
                        if sub.is_dir() and sub.name != "skill-creator":
                            for md_p in sub.rglob("*.md"):
                                other_parts.append(md_p.read_text(encoding="utf-8", errors="ignore"))
                other_text = "\n".join(other_parts)
                if rf.name not in other_text:
                    orphans.append(rf.name)
            if orphans:
                self.log_warn(f"[Orphan Reference] Có tài liệu chưa được liên kết từ SKILL.md hay tham chiếu khác: {', '.join(orphans)}")
            elif ref_files:
                self.log_pass(f"[Reference Graph] Toàn bộ {len(ref_files)} tệp trong references/ đều có liên kết sử dụng.")

        ex_dir = self.skill_dir / "examples"
        tpl_dir = self.skill_dir / "templates"
        scr_dir_corpus = self.skill_dir / "scripts"
        has_runnable_scripts_dir = scr_dir_corpus.is_dir() and any(
            p.name != "__init__.py" and not p.name.startswith("test_")
            for p in scr_dir_corpus.glob("*.py")
        )
        if ex_dir.is_dir() or tpl_dir.is_dir() or has_runnable_scripts_dir:
            md_parts: List[str] = []
            sm_p = self.skill_dir / "SKILL.md"
            if sm_p.is_file():
                md_parts.append(sm_p.read_text(encoding="utf-8", errors="ignore"))
            if ref_dir.is_dir():
                for rf in sorted(ref_dir.glob("*.md")):
                    md_parts.append(rf.read_text(encoding="utf-8", errors="ignore"))
            sub_dir = self.skill_dir / "subskills"
            if sub_dir.is_dir():
                for sub in sorted(sub_dir.iterdir()):
                    if sub.is_dir() and sub.name != "skill-creator":
                        for md_p in sorted(sub.rglob("*.md")):
                            md_parts.append(md_p.read_text(encoding="utf-8", errors="ignore"))
            md_corpus_text = "\n".join(md_parts)
            py_parts: List[str] = []
            if scr_dir_corpus.is_dir():
                for py_p in sorted(scr_dir_corpus.glob("*.py")):
                    py_parts.append(py_p.read_text(encoding="utf-8", errors="ignore"))
            corpus_text = md_corpus_text + "\n" + "\n".join(py_parts)

            if ex_dir.is_dir():
                orphan_examples = [
                    ef.name for ef in sorted(ex_dir.glob("*.md")) if ef.name not in corpus_text
                ]
                if orphan_examples:
                    self.log_warn(
                        f"[Orphan Example] Có ví dụ trong examples/ chưa được liên kết: {', '.join(orphan_examples)}"
                    )

            if tpl_dir.is_dir():
                orphan_templates = [
                    tf.name
                    for tf in sorted(tpl_dir.iterdir())
                    if tf.is_file() and tf.name not in corpus_text
                ]
                if orphan_templates:
                    self.log_warn(
                        f"[Orphan Template] Có khuôn mẫu trong templates/ chưa được liên kết: {', '.join(orphan_templates)}"
                    )

            if has_runnable_scripts_dir:
                orphan_scripts: List[str] = []
                for py_p in sorted(scr_dir_corpus.glob("*.py")):
                    if py_p.name == "__init__.py" or py_p.name.startswith("test_"):
                        continue
                    py_txt = py_p.read_text(encoding="utf-8", errors="ignore")
                    if re.search(r"""(?m)^if\s+__name__\s*==\s*["']__main__["']\s*:""", py_txt):
                        if py_p.name not in md_corpus_text:
                            orphan_scripts.append(py_p.name)
                if orphan_scripts:
                    self.log_warn(
                        f"[Orphan Script] Có script CLI trong scripts/ chưa được nhắc tên trong tài liệu: {', '.join(orphan_scripts)}"
                    )

        total_scripts = self.cli_telemetry.get("total_scripts", 0)
        if total_scripts > 10:
            self.log_warn(f"[Tool Overload] Gói có {total_scripts} script CLI (> 10), nên gộp lệnh con hoặc tách tầng để giảm nhiễu chọn công cụ.")

        skill_file = self.skill_dir / "SKILL.md"
        if skill_file.is_file():
            content = skill_file.read_text(encoding="utf-8", errors="ignore")
            fm_raw, _, _, _ = parse_yaml_frontmatter_fields(content)
            if fm_raw:
                m_tools = re.search(r"^allowed-tools:\s*(.+)$", fm_raw, re.MULTILINE)
                if m_tools:
                    items = [x for x in re.split(r"[\s,]+", m_tools.group(1).strip("[]\"' ")) if x]
                    if len(items) > 10:
                        self.log_warn(f"[Tool Overload] YAML allowed-tools khai báo {len(items)} công cụ (> 10).")

            # Cảnh báo tệp .md ở thư mục gốc của gói ngoài SKILL.md và CHANGELOG.md không được liên kết
            root_unlinked: List[str] = []
            for root_md in sorted(self.skill_dir.glob("*.md")):
                if root_md.name in ("SKILL.md", "CHANGELOG.md"):
                    continue
                if root_md.name == "CONNECTORS.md" and "~~" in content:
                    continue
                if root_md.name not in content:
                    root_unlinked.append(root_md.name)
            if root_unlinked:
                self.log_warn(f"[Orphan Root Doc] Tệp .md ở gốc gói chưa được liên kết từ SKILL.md: {', '.join(root_unlinked)}")

            # Cảnh báo IP LAN nội bộ trong Gói Trắng SKILL.md
            lan_ips = re.findall(r"\b(?:192\.168\.\d{1,3}\.\d{1,3}|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b", content)
            if lan_ips:
                self.log_warn(f"[Portability Gate] SKILL.md chứa địa chỉ IP nội bộ ({lan_ips[0]}), nên chuyển sang JD.md.")

    check_seven_tier_hygiene = check_six_aspects_hygiene

    def check_overfitting_and_benchmark_leakage(self):
        """Phát hiện rò rỉ mã đề benchmark (T1..T39, V01..V30, H01..H20, S01..S06, PROVEN_*) và regex vá 1 lần (Overfitting Gate)."""
        skip_md_dirs = {"examples", "exemplars", "stories", "cartridges", "evals", "assets", "skill-creator"}
        artifact_leak_re = re.compile(r"\b(?:PROVEN|BRIEF|FW(?:_V\d+)?)_(?:T\d+|H\d+|V\d+|S\d+)\b")
        scoreboard_leak_re = re.compile(
            r"(?:\bBlind\s+Test\s+v\d|\bWIN\s*=\s*\d+/\d+|\bFW_MEAN\s*=|\bTURING_PASS\s*[>=])"
        )
        case_tok = r"(?:T(?:[1-9]|[12]\d|3\d)|V(?:0[1-9]|[12]\d|30)|H(?:0[1-9]|1\d|20)|S0[1-6])"
        case_id_re = re.compile(
            r"(?<!Mode\s)(?<!Tier\s)(?<!Stage\s)(?<!Level\s)(?<!Sub\s)(?<!Step\s)"
            rf"(?:\(\s*`?{case_tok}`?(?:\s*[,/]\s*`?{case_tok}`?)*\s*\)"
            rf"|(?<![A-Za-zÀ-ỹ])(?:tại|ở)\s+`?{case_tok}`?(?![A-Za-z0-9_]))"
        )
        long_literal_regex_re = re.compile(
            r"[A-Za-zÀ-ỹ']+(?:\\s\+[A-Za-zÀ-ỹ']+){6,}"
        )

        leaks: List[str] = []
        advisories: List[str] = []

        md_targets: List[Path] = []
        skill_md = self.skill_dir / "SKILL.md"
        if skill_md.is_file():
            md_targets.append(skill_md)
        ref_dir = self.skill_dir / "references"
        if ref_dir.is_dir():
            for md_f in sorted(ref_dir.rglob("*.md")):
                rel_parts = set(md_f.relative_to(self.skill_dir).parts[:-1])
                if rel_parts & skip_md_dirs:
                    continue
                md_targets.append(md_f)

        for md_f in md_targets:
            rel_name = str(md_f.relative_to(self.skill_dir)).replace("\\", "/")
            in_fence = False
            for idx, ln in enumerate(md_f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                stripped = ln.strip()
                if stripped.startswith("```"):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                if artifact_leak_re.search(ln) or scoreboard_leak_re.search(ln) or case_id_re.search(ln):
                    leaks.append(f"{rel_name}:L{idx}")

        scr_dir = self.skill_dir / "scripts"
        if scr_dir.is_dir():
            for py_f in sorted(scr_dir.rglob("*.py")):
                rel_parts = set(py_f.relative_to(self.skill_dir).parts)
                if py_f.name == "lint_skill_package.py" or rel_parts & {"tests", "__pycache__", "skill-creator"}:
                    continue
                rel_name = str(py_f.relative_to(self.skill_dir)).replace("\\", "/")
                for idx, ln in enumerate(py_f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if artifact_leak_re.search(ln):
                        leaks.append(f"{rel_name}:L{idx}")
                    if long_literal_regex_re.search(ln):
                        advisories.append(f"{rel_name}:L{idx}")

        self.cli_telemetry["overfit_leaks"] = leaks[:10]
        self.cli_telemetry["overfit_regex_advisories"] = advisories[:10]

        if leaks:
            self._log_v5(
                f"[OVERFIT_BENCHMARK_LEAK] Phát hiện rò mã đề/bảng điểm benchmark vào gói kỹ năng ({', '.join(leaks[:5])}). Hãy trừu tượng hóa về nguyên lý tổng quát."
            )
        if advisories:
            self.log_warn(
                f"[OVERFIT_REGEX_ADVISORY] Phát hiện {len(advisories)} nhánh regex chữ ghép dài >= 7 từ có nguy cơ vá 1 lần ({', '.join(advisories[:4])}); rà soát khi chạy /skill reflect --mode maintain."
            )
        if not leaks and not advisories:
            self.log_pass("[Overfitting Gate] Không phát hiện rò rỉ mã đề benchmark hay regex vá cá biệt trong gói kỹ năng.")

    def check_ssot_cross_project_boundary(self):
        """[SSOT-BOUNDARY] Chặn ghi cứng số phiên bản/số đếm của dự án khác ngoài vùng sở hữu."""
        script_dir = Path(__file__).resolve().parent
        cfg_path = script_dir.parent / "config" / "ssot_boundaries.json"
        if not cfg_path.is_file():
            return
        if str(script_dir) not in sys.path:
            sys.path.insert(0, str(script_dir))
        import ssot_leak_guard as slg  # noqa: E402

        ws_root = slg.DEFAULT_WORKSPACE
        res = slg.run_guard(workspace=ws_root, config_path=cfg_path, paths=[str(self.skill_dir)])
        findings = res.get("findings", [])
        self.cli_telemetry["ssot_leak_count"] = len(findings)
        if not findings:
            self.log_pass("[SSOT Boundary Gate] Không ghi cứng phiên bản/số đếm của dự án khác.")
            return
        for item in findings[:5]:
            msg = (
                f"[SSOT_CROSS_PROJECT_HARDCODE] {item['file']}:L{item['line']} ghi cứng '{item['matched']}' "
                f"({item['project_id']}). {item['suggested_fix']}"
            )
            self._log_v5(msg)

    def check_changelog_standard(self):
        """[12-Container Ontology] Kiểm chuẩn CHANGELOG.md (Keep a Changelog: phiên bản + Added/Changed/Fixed)."""
        cl_path = self.skill_dir / "CHANGELOG.md"
        ver_re = re.compile(
            r"(?m)^##\s+(?:\[?(?:v?\d+\.\d+(?:\.\d+)?[^\s\]]*|Unreleased)\]?(?:\s*[-—–]\s*\d{4}-\d{2}-\d{2})?|\d{4}-\d{2}-\d{2})"
        )
        sec_re = re.compile(r"(?im)^###\s+(?:Added|Changed|Fixed)\b")

        if not cl_path.is_file():
            if self.strict_changelog:
                self.log_err("[CHANGELOG] Thiếu tệp CHANGELOG.md (--strict-changelog).")
            elif not self.is_subskill:
                self.log_warn(
                    "[CHANGELOG] Khuyến nghị bổ sung CHANGELOG.md theo chuẩn Keep a Changelog (## [x.y.z] - YYYY-MM-DD với ### Added / Changed / Fixed)."
                )
            return

        text = cl_path.read_text(encoding="utf-8", errors="ignore")
        if not text.strip():
            self.log_err("[CHANGELOG] CHANGELOG.md rỗng (sai cú pháp nặng).")
            return

        m_ver = ver_re.search(text)
        if not m_ver:
            self.log_err("[CHANGELOG] CHANGELOG.md sai cú pháp nặng: thiếu đề mục phiên bản/ngày (ví dụ '## [1.0.0] - YYYY-MM-DD').")
            return

        tail_body = text[m_ver.end() :].strip()
        if not tail_body:
            self.log_err("[CHANGELOG] CHANGELOG.md sai cú pháp nặng: có tiêu đề phiên bản nhưng không có nội dung thay đổi.")
            return

        if not sec_re.search(text):
            msg = "[CHANGELOG] CHANGELOG.md thiếu phân mục chuẩn '### Added / Changed / Fixed'."
            if self.strict_changelog:
                self.log_err(msg)
            else:
                self.log_warn(msg)
            return

        self.log_pass("[CHANGELOG] CHANGELOG.md đạt chuẩn Keep a Changelog (phiên bản + Added/Changed/Fixed).")

    def check_four_layer_anatomy(self):
        l1 = (self.skill_dir / "SKILL.md").exists()
        ref_dir = self.skill_dir / "references"
        l2 = ref_dir.exists() and any(ref_dir.glob("*.md"))
        tpl_dir = self.skill_dir / "templates"
        l3 = tpl_dir.exists() and any(tpl_dir.iterdir())
        scr_dir = self.skill_dir / "scripts"
        l4 = scr_dir.exists() and (any(scr_dir.rglob("*.py")) or any(scr_dir.rglob("*.sh")))

        layers = [("Lớp 1 (SKILL.md)", l1), ("Lớp 2 (references/)", l2), ("Lớp 3 (templates/)", l3), ("Lớp 4 (scripts/)", l4)]
        present = [n for n, ex in layers if ex]
        missing = [
            n for n, ex in layers
            if not ex and not (self.is_scripts_exempt and n == "Lớp 4 (scripts/)")
        ]

        if len(present) == 4:
            self.log_pass("Gói Skill đạt chuẩn 4 Lớp Giải Phẫu Hoàn Chỉnh.")
        elif self.is_scripts_exempt and l1 and l2 and not missing:
            label_mode = "Cấp 3+7A thuần giao tiếp" if 7 in self.build_aspects_detected else "Cấp 3 thuần giao tiếp"
            self.log_pass(f"Gói {label_mode} đạt chuẩn (miễn scripts/): Có {', '.join(present)}.")
        elif l1 and (l2 or l4):
            self.log_pass(f"Cấu trúc đạt chuẩn tối thiểu: Có {', '.join(present)}.")
            if missing and not self.is_subskill:
                self.log_warn(f"Khuyến nghị nâng cấp Enterprise: Chưa có {', '.join(missing)}.")
        else:
            self.log_warn(f"Cấu trúc chưa đạt chuẩn Progressive Disclosure: Thiếu {', '.join(missing)}.")

    def to_dict(self) -> Dict[str, Any]:
        rep: Dict[str, Any] = {
            "skill": self.skill_dir.name,
            "path": str(self.skill_dir),
            "strict_v5": self.strict_v5,
            "build_aspects_declared": self.build_aspects_declared,
            "build_aspects_detected": self.build_aspects_detected,
            "coordination_mode": self.coordination_mode,
            "is_aspect3_speak_only": self.is_aspect3_speak_only,
            "is_aspect2_speak_only": self.is_aspect3_speak_only,
            "detected_tier": self.detected_tier,
            "is_tier2_speak_only": self.is_tier2_speak_only,
            "passes": len(self.passes),
            "warnings": len(self.warnings),
            "errors": len(self.errors),
            "status": "APPROVED" if not self.errors else "REJECTED",
            "warning_messages": self.warnings,
            "error_messages": self.errors,
            "cli_telemetry": self.cli_telemetry,
        }
        if self.errors:
            rep["error_hint"] = "Fix listed error_messages in SKILL.md/scripts and re-run lint_skill_package.py --strict-v5."
        return rep

    def print_report(self):
        print(f"\n📊 KẾT QUẢ KIỂM ĐỊNH CHI TIẾT:")
        print(f"----------------------------------------------------------------------")
        for p in self.passes:
            print(f"  ✅ [PASS]    {p}")
        for w in self.warnings:
            print(f"  ⚠️ [WARNING] {w}")
        for e in self.errors:
            print(f"  ❌ [ERROR]   {e}")
        print(f"----------------------------------------------------------------------")
        print(f"📈 TỔNG KẾT: {len(self.passes)} Pass | {len(self.warnings)} Cảnh báo | {len(self.errors)} Lỗi")
        if len(self.errors) == 0:
            print(f"🏆 TRẠNG THÁI: CHẤP THUẬN NGHIỆM THU (APPROVED)\n")
        else:
            print(f"⛔ TRẠNG THÁI: TỪ CHỐI (CẦN SỬA CHỮA LỖI TRƯỚC KHI BÀN GIAO)\n")


class AgentJDLinter:
    """Linter kiểm định Khế ước Nhân sự Agent (JD.md) chuẩn v4.0/v5.0."""

    def __init__(self, jd_path: str, strict_v5: bool = False):
        self.jd_file = Path(jd_path).resolve()
        self.strict_v5 = strict_v5
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.passes: List[str] = []
        self.cli_telemetry: Dict[str, Any] = {}

    def log_pass(self, msg: str):
        self.passes.append(msg)

    def log_warn(self, msg: str):
        self.warnings.append(msg)

    def log_err(self, msg: str):
        self.errors.append(msg)

    def _log_v5(self, msg: str):
        if self.strict_v5:
            self.log_err(msg)
        else:
            self.log_warn(msg)

    def lint_all(self, quiet: bool = False) -> bool:
        if not quiet:
            print(f"\n{'='*70}")
            print(f"🔍 BẮT ĐẦU KIỂM TOÁN KHẾ ƯỚC AGENT (JD LINT): {self.jd_file.name}")
            print(f"📍 Đường dẫn: {self.jd_file}")
            print(f"{'='*70}\n")

        if not self.jd_file.exists() or not self.jd_file.is_file():
            self.log_err(f"Tệp JD không tồn tại: {self.jd_file}")
            if not quiet:
                self.print_report()
            return False

        raw = self.jd_file.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            self.log_err("JD.md chứa UTF-8 BOM.")
        content = raw.decode("utf-8", errors="ignore")
        line_count = len(content.splitlines())

        # 1. Ngân sách dòng
        if line_count > JD_ERROR_LINES or (self.strict_v5 and line_count > JD_WARN_LINES):
            self.log_err(f"[Bảng chuẩn #4] JD.md có {line_count} dòng, vượt ngưỡng ({JD_WARN_LINES if self.strict_v5 else JD_ERROR_LINES} dòng).")
        elif line_count > JD_WARN_LINES:
            self.log_warn(f"[Bảng chuẩn #4] JD.md có {line_count} dòng, nên gọn dưới {JD_WARN_LINES} dòng.")
        else:
            self.log_pass(f"Ngân sách dòng JD.md: {line_count} dòng (≤ {JD_WARN_LINES} dòng).")

        # 1b. 4 nhóm nội dung bắt buộc + 1 nên có
        for name, required, present in detect_jd_content_groups(content):
            if present:
                self.log_pass(f"[Bảng chuẩn #5] Có nhóm nội dung '{name}'.")
            elif required:
                self.log_err(f"[Bảng chuẩn #5] Thiếu nhóm nội dung bắt buộc '{name}'.")
            else:
                self._log_v5(f"[Bảng chuẩn #5] Thiếu nhóm nội dung '{name}'.")

        # 1c. v5.0 Environment & Wakeup sections (cho phép absolute file:///c:/ & đường dẫn POSIX/Windows trong codeblock)
        has_env = "<environment_and_paths>" in content or bool(re.search(r"(?im)^#{2,3}\s+.*(môi trường|environment)", content))
        has_wakeup = "<wakeup_and_schedule>" in content or bool(re.search(r"(?im)^#{2,3}\s+.*(lịch thức|nhịp sinh học|wakeup|schedule)", content))
        if has_env and has_wakeup:
            self.log_pass("[v5.0 Two-Contract] JD.md có đủ <environment_and_paths> & <wakeup_and_schedule>.")
        else:
            miss = [k for k, ok in [("<environment_and_paths>", has_env), ("<wakeup_and_schedule>", has_wakeup)] if not ok]
            self._log_v5(f"[v5.0 Two-Contract] JD.md thiếu khối môi trường/nhịp sinh học: {', '.join(miss)}.")

        # 2. YAML Frontmatter
        if not content.startswith("---"):
            self.log_err("Tệp JD.md thiếu mở đầu YAML Frontmatter '---'.")
        else:
            fm_match = re.search(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
            if not fm_match:
                self.log_err("YAML Frontmatter trong JD.md không hợp lệ.")
            else:
                fm_text = fm_match.group(1)
                for req in ["id:", "agent_id:", "alias:", "title:", "domain:", "status:", "version:"]:
                    if req in fm_text:
                        self.log_pass(f"Frontmatter có trường: '{req}'")
                    else:
                        self._log_v5(f"Frontmatter thiếu trường: '{req}'")

        # 3. Phân định thẩm quyền & công cụ
        if "can_decide:" in content and "must_escalate:" in content:
            self.log_pass("Có phân định ranh giới thẩm quyền (can_decide vs must_escalate).")
        else:
            self._log_v5("Thiếu phân định ranh giới thẩm quyền (can_decide vs must_escalate).")

        if any(term in content.lower() for term in ["tool whitelist", "phân quyền sử dụng công cụ", "công cụ được phép", "least privilege", "skills_owned", "<tool_bag>"]):
            self.log_pass("Có quy định phân quyền công cụ hoặc liên kết kỹ năng.")
        else:
            self._log_v5("Thiếu bảng phân quyền công cụ (<tool_bag> / Tool Whitelist).")

        # 4. Bỏ qua khối code/backtick khi quét đường dẫn cứng trong văn xuôi (POSIX /Users, Linux /home, Windows C:\ trong code được phép trong JD.md v5.0)
        prose_only = _strip_code_spans(content)
        abs_matches = re.findall(r"['\"]([a-zA-Z]:[\\/][^'\"]+)['\"]", prose_only)
        if abs_matches:
            self.log_warn(f"Phát hiện đường dẫn cứng trong văn xuôi: '{abs_matches[0]}'. Nên dùng link file:/// hoặc khối code/backtick.")
        else:
            self.log_pass("JD.md phân tách sạch đường dẫn tuyệt đối (link file:/// & code block hợp lệ v5.0).")

        # 5. Đồng bộ 4 Mắt Xích & Broken Links
        self.check_progressive_disclosure_chain_sync(content)
        self.check_broken_links_in_jd(content)

        if not quiet:
            self.print_report()
        return len(self.errors) == 0

    def check_broken_links_in_jd(self, content: str):
        txt_no_inline = _strip_code_spans(content)
        broken = []
        for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", txt_no_inline):
            target = m.group(2).strip()
            if target.startswith(("http://", "https://", "mailto:", "#", "conversation://")):
                continue
            clean_t = target.split("#")[0].strip()
            if not clean_t:
                continue
            if clean_t.startswith("file:///"):
                p_str = clean_t[len("file:///"):].replace("%3A", ":").replace("%20", " ")
                resolved = Path(p_str)
            else:
                resolved = (self.jd_file.parent / clean_t).resolve()
            if not resolved.exists():
                broken.append(target)
        if broken:
            for b in broken:
                self.log_err(f"Liên kết đứt gãy (Broken Link) trong {self.jd_file.name}: '{b}' không tồn tại.")
        else:
            self.log_pass("Toàn bộ liên kết Markdown trong JD.md đều tồn tại hợp lệ (0 Broken Links).")

    def check_progressive_disclosure_chain_sync(self, content: str):
        ver_m = re.search(r"^version:\s*['\"]?([^'\"\n]+)['\"]?", content, re.MULTILINE)
        jd_ver = ver_m.group(1).strip() if ver_m else None

        parent_jd = None
        if self.jd_file.parent.parent.name == "subskills":
            parent_jd = self.jd_file.parent.parent.parent / "JD.md"
        elif self.jd_file.parent.name == "specs" and (self.jd_file.parent.parent / "JD.md").exists():
            parent_jd = self.jd_file.parent.parent / "JD.md"

        if parent_jd and parent_jd.exists():
            p_txt = parent_jd.read_text(encoding="utf-8", errors="ignore")
            p_ver_m = re.search(r"^version:\s*['\"]?([^'\"\n]+)['\"]?", p_txt, re.MULTILINE)
            p_ver = p_ver_m.group(1).strip() if p_ver_m else None
            if jd_ver and p_ver and jd_ver.lstrip("v") != p_ver.lstrip("v"):
                self._log_v5(f"[VERSION-SYNC] Lệch phiên bản giữa Tổ con ({jd_ver}) và Agent mẹ {parent_jd.parent.name}/JD.md ({p_ver}).")
            else:
                self.log_pass(f"[VERSION-SYNC] Đồng bộ phiên bản giữa Tổ con và Agent mẹ ({jd_ver}).")

        fm_m = re.match(r"^---\s*\n(.*?)\n---", content.lstrip("\ufeff"), re.DOTALL)
        fm_zone = fm_m.group(1) if fm_m else content
        owned_list: List[str] = []
        fm_lines = fm_zone.splitlines()
        for idx, line in enumerate(fm_lines):
            sm_hdr = re.match(r"^\s*skills_owned\s*:\s*(.*)$", line)
            if not sm_hdr:
                continue
            raw_val = sm_hdr.group(1).strip()
            if raw_val.startswith("[") and "]" in raw_val:
                inner = raw_val[1:raw_val.index("]")]
                for part in inner.split(","):
                    tok = part.strip().strip("\"'").strip()
                    if tok and re.fullmatch(r"[a-zA-Z0-9_:-]+", tok):
                        owned_list.append(tok)
                break
            val_no_comment = re.sub(r"(?:^|\s+)#.*$", "", raw_val).strip()
            if val_no_comment == "":
                j = idx + 1
                while j < len(fm_lines):
                    sub_ln = fm_lines[j]
                    if sub_ln.strip() == "" or sub_ln.lstrip().startswith("#"):
                        j += 1
                        continue
                    item_m = re.match(r"^\s*-\s+(.+)$", sub_ln)
                    if not item_m:
                        break
                    tok = re.sub(r"(?:^|\s+)#.*$", "", item_m.group(1)).strip().strip("\"'").strip()
                    if tok and re.fullmatch(r"[a-zA-Z0-9_:-]+", tok):
                        owned_list.append(tok)
                    j += 1
                break
            tok = val_no_comment.strip("\"'").strip()
            if tok and re.fullmatch(r"[a-zA-Z0-9_:-]+", tok):
                owned_list.append(tok)
            break

        if owned_list and jd_ver:
            ws_root = _find_cc_workspace_root(self.jd_file)
            if ws_root:
                for owned_skill in owned_list:
                    vault_md = ws_root / "shared_skills" / owned_skill / "SKILL.md"
                    legacy_md = ws_root / ".agents" / "skills" / owned_skill / "SKILL.md"
                    if vault_md.exists():
                        sk_md = vault_md
                    elif legacy_md.exists():
                        sk_md = legacy_md
                    else:
                        sub_cand = next(
                            (
                                p
                                for base in (ws_root / "shared_skills", ws_root / ".agents" / "skills")
                                if base.is_dir()
                                for p in sorted(base.glob(f"*/subskills/{owned_skill}/SKILL.md"))
                                if p.is_file()
                            ),
                            None,
                        )
                        sk_md = sub_cand if sub_cand is not None else legacy_md
                    if sk_md.exists():
                        sk_fm = re.match(r"^---\s*\n(.*?)\n---", sk_md.read_text(encoding="utf-8", errors="ignore"), re.DOTALL)
                        if sk_fm:
                            sk_ver_m = re.search(r"^version:\s*['\"]?([^'\"\n]+)['\"]?", sk_fm.group(1), re.MULTILINE)
                            if sk_ver_m:
                                sk_ver = sk_ver_m.group(1).strip()
                                if sk_ver.lstrip("v") != jd_ver.lstrip("v"):
                                    self._log_v5(f"[OFFICE-SKILL-SYNC] Lệch phiên bản giữa JD.md ({jd_ver}) và {owned_skill}/SKILL.md ({sk_ver}).")
                                else:
                                    self.log_pass(f"[OFFICE-SKILL-SYNC] Đồng bộ phiên bản giữa JD.md và '{owned_skill}' ({jd_ver}).")
                    elif (ws_root / ".agents" / "skills").is_dir():
                        self._log_v5(
                            f"[OFFICE-SKILL-SYNC] Không tìm thấy kỹ năng '{owned_skill}' khai báo trong skills_owned tại .agents/skills/ hoặc shared_skills/."
                        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "jd_file": str(self.jd_file),
            "strict_v5": self.strict_v5,
            "passes": len(self.passes),
            "warnings": len(self.warnings),
            "errors": len(self.errors),
            "status": "APPROVED" if not self.errors else "REJECTED",
            "warning_messages": self.warnings,
            "error_messages": self.errors,
            "cli_telemetry": self.cli_telemetry,
        }

    def print_report(self):
        print(f"\n📊 KẾT QUẢ KIỂM ĐỊNH KHẾ ƯỚC AGENT:")
        print(f"----------------------------------------------------------------------")
        for p in self.passes:
            print(f"  ✅ [PASS]    {p}")
        for w in self.warnings:
            print(f"  ⚠️ [WARNING] {w}")
        for e in self.errors:
            print(f"  ❌ [ERROR]   {e}")
        print(f"----------------------------------------------------------------------")
        print(f"📈 TỔNG KẾT: {len(self.passes)} Pass | {len(self.warnings)} Cảnh báo | {len(self.errors)} Lỗi")
        if len(self.errors) == 0:
            print(f"🏆 TRẠNG THÁI: CHẤP THUẬN NGHIỆM THU (APPROVED)\n")
        else:
            print(f"⛔ TRẠNG THÁI: TỪ CHỐI (CẦN SỬA CHỮA LỖI TRƯỚC KHI BÀN GIAO)\n")


class WorkflowLinter:
    """Kiểm toán chất lượng tài liệu Quy trình Vận hành (Workflow / SOP)."""

    def __init__(self, workflow_file_path: str):
        self.workflow_file = Path(workflow_file_path).resolve()
        self.passes: List[str] = []
        self.warnings: List[str] = []
        self.errors: List[str] = []

    def log_pass(self, msg: str):
        self.passes.append(msg)

    def log_warn(self, msg: str):
        self.warnings.append(msg)

    def log_err(self, msg: str):
        self.errors.append(msg)

    def lint_all(self) -> bool:
        print(f"\n======================================================================")
        print(f"🔄 BẮT ĐẦU KIỂM TOÁN QUY TRÌNH (WORKFLOW LINT): {self.workflow_file.name}")
        print(f"📍 Đường dẫn: {self.workflow_file}")
        print(f"======================================================================\n")

        if not self.workflow_file.exists():
            self.log_err(f"Tệp quy trình không tồn tại: {self.workflow_file}")
            self.print_report()
            return False

        content = self.workflow_file.read_text(encoding="utf-8", errors="ignore")
        line_count = len(content.splitlines())
        if line_count > 350:
            self.log_err(f"God-Workflow: Quy trình có {line_count} dòng (> 350).")
        elif line_count > 200:
            self.log_warn(f"Quy trình có {line_count} dòng (> 200).")
        else:
            self.log_pass(f"Ngân sách dòng Workflow tối ưu: {line_count} dòng.")

        if re.search(r"(?im)^(id:|#+\s+.*?(workflow|sop|quy\s+trình|pipeline))", content):
            self.log_pass("Tài liệu có định danh ID hoặc Tiêu đề quy trình chuẩn mực.")
        else:
            self.log_warn("Thiếu định danh ID quy trình.")

        if "```mermaid" in content or "flowchart" in content or "sequenceDiagram" in content or re.search(r"(?im)^#{1,3}\s+.*?(chặng|phase|giai\s+đoạn|stage|loop|bước|step)", content):
            self.log_pass("Có sơ đồ dòng chảy hoặc phân chia giai đoạn rõ ràng.")
        else:
            self.log_err("Thiếu phân rã chặng thi công hoặc sơ đồ dòng chảy.")

        if re.search(r"(?im)(tạo\s+phẩm|artifact|handoff|input|output|exit\s+criteria|sản\s+phẩm\s+đầu\s+ra|kết\s+quả)", content):
            self.log_pass("Có định nghĩa tạo phẩm trung gian / bàn giao.")
        else:
            self.log_warn("Thiếu tiêu chuẩn bàn giao.")

        if re.search(r"(?im)(gate|chốt\s+chặn|phê\s+duyệt|kiểm\s+định|human\s+gate|validation|veto|audit|nghiệm\s+thu)", content):
            self.log_pass("Có chốt chặn kiểm soát (Human Gate / Audit).")
        else:
            self.log_warn("Quy trình thiếu chốt chặn kiểm soát.")

        self.print_report()
        return len(self.errors) == 0

    def print_report(self):
        print(f"\n📊 KẾT QUẢ KIỂM ĐỊNH QUY TRÌNH (WORKFLOW):")
        print(f"----------------------------------------------------------------------")
        for p in self.passes:
            print(f"  ✅ [PASS]    {p}")
        for w in self.warnings:
            print(f"  ⚠️ [WARNING] {w}")
        for e in self.errors:
            print(f"  ❌ [ERROR]   {e}")
        print(f"----------------------------------------------------------------------")
        print(f"📈 TỔNG KẾT: {len(self.passes)} Pass | {len(self.warnings)} Cảnh báo | {len(self.errors)} Lỗi")
        if len(self.errors) == 0:
            print(f"🏆 TRẠNG THÁI: CHẤP THUẬN NGHIỆM THU (APPROVED)\n")
        else:
            print(f"⛔ TRẠNG THÁI: TỪ CHỐI\n")


def _load_eval_expected_names(eval_cases_path: Path) -> Set[str]:
    raw = json.loads(eval_cases_path.read_text(encoding="utf-8"))
    items = raw.get("cases", raw.get("evals", [])) if isinstance(raw, dict) else raw
    expected: Set[str] = set()
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                val = str(item.get("expected") or item.get("expected_skill") or "").strip()
                if val and val.lower() != "none":
                    expected.add(val)
    return expected


def audit_description_portfolio(
    skills_dirs: List[Path],
    include_subskills: bool = False,
    vault_dir: Optional[Path] = None,
    eval_cases_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Kiểm toán chất lượng description cấp danh mục, phát hiện đối xứng hai chiều, phình Tầng 2 và lệch eval."""
    resolved_dirs = [Path(d).resolve() for d in skills_dirs if Path(d).is_dir()]
    records: List[Dict[str, Any]] = []
    seen: set[str] = set()

    for idx, base in enumerate(resolved_dirs):
        scope = "workspace" if idx == 0 else f"extra_{idx}"
        for d in sorted(base.iterdir(), key=lambda x: x.name):
            sm = d / "SKILL.md"
            if not d.is_dir() or not sm.is_file() or d.name in seen:
                continue
            seen.add(d.name)
            txt = sm.read_text(encoding="utf-8", errors="ignore")
            fm_raw, fm_name, desc, has_subs = parse_yaml_frontmatter_fields(txt)
            fm_dict, yaml_err = validate_yaml_frontmatter_syntax(fm_raw)
            has_wtu = bool(
                (isinstance(fm_dict, dict) and "when_to_use" in fm_dict)
                or (fm_raw and re.search(r"(?m)^when_to_use\s*:", fm_raw))
            )
            is_hub = _is_hub_skill(d, has_subs)
            analysis = analyze_description_quality(
                desc=desc,
                skill_name=d.name,
                is_hub=is_hub,
                has_when_to_use=has_wtu,
                yaml_error=yaml_err,
            )
            records.append({
                "skill": d.name,
                "name": fm_name or d.name,
                "scope": scope,
                "path": str(sm),
                "is_hub": is_hub,
                "len": analysis["len"],
                "max_len": analysis["max_len"],
                "pos_part": analysis["pos_part"],
                "neg_part": analysis["neg_part"],
                "desc": desc,
                "issues": analysis["findings"],
            })

    active_names = {r["skill"] for r in records}
    by_name = {r["skill"]: r for r in records}
    issue_skills = [
        {
            "skill": r["skill"],
            "scope": r["scope"],
            "len": r["len"],
            "max_len": r["max_len"],
            "issues": r["issues"],
        }
        for r in records
        if r["issues"]
    ]

    broken_cross_refs: List[Dict[str, str]] = []
    asymmetric_exclusions: List[Dict[str, str]] = []
    seen_asym: set[Tuple[str, str]] = set()
    for r in records:
        refs = DESC_CROSS_REF_RE.findall(r["desc"])
        for ref in refs:
            if ref != r["skill"] and ref not in active_names:
                broken_cross_refs.append({"skill": r["skill"], "target": ref})
        neg_refs = DESC_CROSS_REF_RE.findall(r["neg_part"])
        for ref in neg_refs:
            if ref == r["skill"] or ref not in by_name:
                continue
            target_neg = by_name[ref]["neg_part"]
            mentions_back = bool(
                re.search(rf"(?<![A-Za-z0-9_.:/-])/{re.escape(r['skill'])}(?![A-Za-z0-9_-])|(?<![A-Za-z0-9_-]){re.escape(r['skill'])}(?![A-Za-z0-9_-])", target_neg, re.IGNORECASE)
            )
            if not mentions_back and (r["skill"], ref) not in seen_asym:
                seen_asym.add((r["skill"], ref))
                asymmetric_exclusions.append({
                    "from_skill": r["skill"],
                    "excludes": ref,
                    "reason": f"{r['skill']} loại trừ /{ref}, nhưng {ref} không tách ngược lại {r['skill']}.",
                })

    tier2_bloat: List[Dict[str, Any]] = []
    tier2_total = 0
    if include_subskills:
        for base in resolved_dirs:
            for sm in sorted(base.glob("*/subskills/*/SKILL.md")):
                sub_dir = sm.parent
                if sub_dir.name == "skill-creator" or (sub_dir / "UPSTREAM_VENDOR.md").is_file():
                    continue
                tier2_total += 1
                txt = sm.read_text(encoding="utf-8", errors="ignore")
                fm_raw, _, desc, has_subs = parse_yaml_frontmatter_fields(txt)
                fm_dict, yaml_err = validate_yaml_frontmatter_syntax(fm_raw)
                has_wtu = bool((isinstance(fm_dict, dict) and "when_to_use" in fm_dict) or (fm_raw and re.search(r"(?m)^when_to_use\s*:", fm_raw)))
                an = analyze_description_quality(desc, sub_dir.name, is_hub=has_subs, has_when_to_use=has_wtu, yaml_error=yaml_err)
                if an["findings"]:
                    tier2_bloat.append({
                        "skill": f"{sub_dir.parent.parent.name}/{sub_dir.name}",
                        "scope": "subskill",
                        "len": an["len"],
                        "max_len": an["max_len"],
                        "promotion_blocked": True,
                        "issue_codes": [f["code"] for f in an["findings"]],
                    })
    if vault_dir and Path(vault_dir).is_dir():
        vroot = Path(vault_dir).resolve()
        for sm in sorted(vroot.glob("**/SKILL.md")):
            sdir = sm.parent
            if sdir.name == "skill-creator" or (sdir / "UPSTREAM_VENDOR.md").is_file():
                continue
            tier2_total += 1
            txt = sm.read_text(encoding="utf-8", errors="ignore")
            fm_raw, _, desc, has_subs = parse_yaml_frontmatter_fields(txt)
            fm_dict, yaml_err = validate_yaml_frontmatter_syntax(fm_raw)
            has_wtu = bool((isinstance(fm_dict, dict) and "when_to_use" in fm_dict) or (fm_raw and re.search(r"(?m)^when_to_use\s*:", fm_raw)))
            an = analyze_description_quality(desc, sdir.name, is_hub=has_subs, has_when_to_use=has_wtu, yaml_error=yaml_err)
            if an["findings"]:
                tier2_bloat.append({
                    "skill": str(sdir.relative_to(vroot)).replace("\\", "/"),
                    "scope": "shared_skills",
                    "len": an["len"],
                    "max_len": an["max_len"],
                    "promotion_blocked": True,
                    "issue_codes": [f["code"] for f in an["findings"]],
                })

    eval_drift: Optional[Dict[str, Any]] = None
    if eval_cases_path and Path(eval_cases_path).is_file():
        expected = _load_eval_expected_names(Path(eval_cases_path))
        stale = sorted(expected - active_names)
        missing = sorted(active_names - expected)
        eval_drift = {
            "eval_file": str(Path(eval_cases_path).resolve()),
            "active_skills_count": len(active_names),
            "eval_expected_count": len(expected),
            "stale_skills_in_eval": stale,
            "missing_skills_in_eval": missing,
            "drift_detected": bool(stale or missing),
        }

    total_chars = sum(r["len"] for r in records)
    budget = simulate_skills_budget(resolved_dirs if resolved_dirs else skills_dirs)
    all_clean = (
        len(issue_skills) == 0
        and len(broken_cross_refs) == 0
        and len(asymmetric_exclusions) == 0
        and (eval_drift is None or not eval_drift["drift_detected"])
    )
    return {
        "tier1_count": len(records),
        "total_desc_chars": total_chars,
        "avg_desc_chars": round(total_chars / len(records), 1) if records else 0.0,
        "budget": budget,
        "passed_clean_count": len(records) - len(issue_skills),
        "issue_skills_count": len(issue_skills),
        "issue_skills": issue_skills,
        "broken_cross_refs": broken_cross_refs,
        "asymmetric_exclusions": asymmetric_exclusions,
        "tier2_scanned_count": tier2_total,
        "tier2_bloat_count": len(tier2_bloat),
        "tier2_bloat": tier2_bloat,
        "eval_drift": eval_drift,
        "all_clean": all_clean,
    }


def lint_all_skills(
    skills_dir_path: str,
    strict_v5: bool = False,
    strict_stn: bool = False,
    as_json: bool = False,
    rejected_out: Optional[List[str]] = None,
    strict_changelog: bool = False,
) -> bool:
    """Kiểm toán toàn bộ các kỹ năng trong một thư mục + đo ngân sách shortest-first."""
    skills_dir = Path(skills_dir_path).resolve()
    if not skills_dir.exists():
        print(f"[ERROR] Không tìm thấy thư mục: {skills_dir}")
        sys.exit(1)

    subdirs = [d for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").exists()]
    summary = []
    for d in sorted(subdirs, key=lambda x: x.name):
        linter = SkillLinter(str(d), strict_v5=strict_v5, strict_stn=strict_stn, strict_changelog=strict_changelog)
        linter.lint_all(quiet=True)
        summary.append(linter.to_dict())

    budget = simulate_skills_budget(skills_dir)
    all_ok = all(s["status"] == "APPROVED" for s in summary)
    bad_names = [s["skill"] for s in summary if s["status"] != "APPROVED"]
    if rejected_out is not None:
        rejected_out.extend(bad_names)
    if as_json:
        payload: Dict[str, Any] = {"skills_count": len(summary), "all_approved": all_ok, "budget": budget, "summary": summary}
        if not all_ok:
            payload["error"] = f"{len(bad_names)} skill(s) rejected: {', '.join(bad_names[:5])}"
            payload["error_hint"] = "Run lint_skill_package.py --path <skill_dir> --strict-v5 on rejected skills."
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return all_ok

    print(f"\n🚀 QUÉT KIỂM TOÁN TOÀN BỘ HỆ THỐNG KỸ NĂNG: {len(subdirs)} skills tại {skills_dir}")
    print(f"📦 Ngân sách <skills>: {budget['total_chars']} chars (evicted={len(budget['evicted'])}, hard_limit={budget['hard_limit']})")
    print("=" * 80)
    print(f"{'Skill Name':<32} | {'Pass':<6} | {'Warn':<6} | {'Error':<6} | {'Status':<10}")
    print("-" * 80)
    for s in summary:
        icon = "🟢" if s["status"] == "APPROVED" else "🔴"
        print(f"{s['skill']:<32} | {s['passes']:<6} | {s['warnings']:<6} | {s['errors']:<6} | {icon} {s['status']}")
    print("=" * 80)
    return all_ok


def _append_lint_telemetry(
    office_dir: Optional[str],
    cmd_name: str,
    exit_code: int,
    duration_ms: int,
    error_detail: Optional[str] = None,
    skill_name: str = "unknown",
    log_filename: str = "cli_telemetry.jsonl",
):
    if not office_dir:
        return
    od = Path(office_dir).resolve()
    if not od.is_dir():
        return
    log_path = od / "reports" / log_filename
    log_path.parent.mkdir(parents=True, exist_ok=True)
    rec = {
        "ts": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "skill": skill_name,
        "cmd": cmd_name,
        "exit_code": exit_code,
        "duration_ms": duration_ms,
        "dry_run": False,
        "error_code": "LINT_FAIL" if exit_code != 0 else None,
    }
    if error_detail:
        rec["error_detail"] = error_detail[:240]
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Lint Skill, Agent JD, Workflow & AGENTS.md CLI v5.0")
    parser.add_argument("--path", "-p", default=None, help="Đường dẫn tới thư mục Skill cần kiểm toán")
    parser.add_argument("--jd", default=None, help="Đường dẫn tới tệp JD.md của Agent cần kiểm toán")
    parser.add_argument("--workflow", "-w", default=None, help="Đường dẫn tới tệp quy trình Workflow/SOP")
    parser.add_argument("--all-skills", default=None, help="Đường dẫn thư mục chứa tất cả skills")
    parser.add_argument("--portfolio", default=None, help="Kiểm toán chất lượng description cấp danh mục trên thư mục skills Tầng 1")
    parser.add_argument("--global-skills", default=None, help="Thư mục skills toàn cục bổ sung cho --portfolio")
    parser.add_argument("--include-subskills", action="store_true", help="Quét thêm subskills/ trong --portfolio")
    parser.add_argument("--vault", default=None, help="Đường dẫn shared_skills bổ sung cho --portfolio")
    parser.add_argument("--eval-cases", default=None, help="Tệp JSON eval để kiểm lệch danh mục trong --portfolio")
    parser.add_argument("--check-agents-md", default=None, help="Kiểm tra ngân sách <= 8 KB của AGENTS.md")
    parser.add_argument("--strict-v5", action="store_true", help="Bật chế độ khóa cứng v5.0 (S.T.N., <office_gateway>, JD <environment_and_paths>/<wakeup_and_schedule>)")
    parser.add_argument("--strict-stn", action="store_true", help="Khóa cứng mô tả S.T.N. <= 180/200 ký tự")
    parser.add_argument("--strict-changelog", action="store_true", help="Khóa cứng kiểm chuẩn CHANGELOG.md (bắt buộc tồn tại và đủ ### Added/Changed/Fixed)")
    parser.add_argument("--audit-overfit", action="store_true", help="Chạy kiểm toán riêng rò rỉ benchmark & regex vá 1 lần (--path hoặc --all-skills)")
    parser.add_argument("--telemetry-office", default=None, help="Ghi telemetry JSONL vào <office>/reports/cli_telemetry.jsonl")
    parser.add_argument("--json", action="store_true", help="Xuất JSON")
    args = parser.parse_args()

    t0 = time.perf_counter()
    if args.audit_overfit:
        targets: List[Path] = []
        if args.path:
            targets = [Path(args.path).resolve()]
        elif args.all_skills:
            base = Path(args.all_skills).resolve()
            targets = sorted([d for d in base.iterdir() if d.is_dir() and (d / "SKILL.md").exists()], key=lambda x: x.name)
        else:
            err_msg = "Cần truyền --path <skill_dir> hoặc --all-skills <dir> khi dùng --audit-overfit."
            print(json.dumps({"status": "REJECTED", "error": err_msg}, ensure_ascii=False, indent=2) if args.json else f"❌ {err_msg}")
            sys.exit(1)

        rows = []
        any_leak = False
        for tgt in targets:
            linter = SkillLinter(str(tgt), strict_v5=args.strict_v5)
            linter.check_skill_md_exists()
            linter.check_overfitting_and_benchmark_leakage()
            leaks = linter.cli_telemetry.get("overfit_leaks", [])
            adv = linter.cli_telemetry.get("overfit_regex_advisories", [])
            if leaks:
                any_leak = True
            rows.append({
                "skill": tgt.name,
                "status": "REJECTED" if (leaks and args.strict_v5) else ("FLAGGED" if (leaks or adv) else "CLEAN"),
                "overfit_leaks": leaks,
                "overfit_regex_advisories": adv,
            })

        payload = {
            "mode": "audit_overfit",
            "skills_count": len(rows),
            "clean_count": sum(1 for r in rows if r["status"] == "CLEAN"),
            "flagged_skills": [r for r in rows if r["status"] != "CLEAN"],
            "all_clean_strict": not any_leak,
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"Overfit Audit: {payload['clean_count']}/{payload['skills_count']} CLEAN (leaks_found={any_leak})")
            for r in payload["flagged_skills"]:
                print(f"  - {r['skill']}: {r['status']} leaks={r['overfit_leaks']} adv={r['overfit_regex_advisories']}")
        sys.exit(1 if (any_leak and args.strict_v5) else 0)
    if args.check_agents_md:
        res = check_agents_md_budget(Path(args.check_agents_md))
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"AGENTS.md check: {'PASS' if res['passed'] else 'FAIL'} ({res['size_bytes']}/{res['max_bytes']} bytes)")
        rc = 0 if res["passed"] else 1
        _append_lint_telemetry(
            args.telemetry_office,
            "lint_skill_package:agents_md",
            rc,
            int((time.perf_counter() - t0) * 1000),
            " | ".join(res["errors"][:2]) if res["errors"] else None,
            skill_name=Path(args.check_agents_md).resolve().parent.name,
        )
        sys.exit(rc)
    elif args.jd:
        linter = AgentJDLinter(args.jd, strict_v5=args.strict_v5)
        success = linter.lint_all(quiet=args.json)
        if args.json:
            print(json.dumps(linter.to_dict(), ensure_ascii=False, indent=2))
        rc = 0 if success else 1
        _append_lint_telemetry(
            args.telemetry_office,
            "lint_skill_package:jd",
            rc,
            int((time.perf_counter() - t0) * 1000),
            " | ".join(linter.errors[:2]) if linter.errors else None,
            skill_name=Path(args.jd).resolve().parent.name,
        )
        sys.exit(rc)
    elif args.workflow:
        linter = WorkflowLinter(args.workflow)
        success = linter.lint_all()
        rc = 0 if success else 1
        _append_lint_telemetry(
            args.telemetry_office,
            "lint_skill_package:workflow",
            rc,
            int((time.perf_counter() - t0) * 1000),
            " | ".join(linter.errors[:2]) if linter.errors else None,
            skill_name=Path(args.workflow).resolve().parent.name,
        )
        sys.exit(rc)
    elif args.portfolio:
        scan_dirs = [Path(args.portfolio).resolve()]
        if args.global_skills:
            scan_dirs.append(Path(args.global_skills).resolve())
        rep = audit_description_portfolio(
            scan_dirs,
            include_subskills=args.include_subskills,
            vault_dir=Path(args.vault).resolve() if args.vault else None,
            eval_cases_path=Path(args.eval_cases).resolve() if args.eval_cases else None,
        )
        rc = 0 if rep["all_clean"] else 1
        if args.json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(
                f"Portfolio descriptions: {rep['passed_clean_count']}/{rep['tier1_count']} clean | "
                f"total={rep['total_desc_chars']}c | broken_refs={len(rep['broken_cross_refs'])} | "
                f"asymmetric={len(rep['asymmetric_exclusions'])} | tier2_bloat={rep['tier2_bloat_count']}"
            )
            if rep["eval_drift"]:
                d = rep["eval_drift"]
                print(
                    f"Eval drift: {d['drift_detected']} (stale={len(d['stale_skills_in_eval'])}, "
                    f"missing={len(d['missing_skills_in_eval'])})"
                )
        sys.exit(rc)
    elif args.all_skills:
        rejected_skills: List[str] = []
        ok = lint_all_skills(
            args.all_skills,
            strict_v5=args.strict_v5,
            strict_stn=args.strict_stn,
            as_json=args.json,
            rejected_out=rejected_skills,
            strict_changelog=args.strict_changelog,
        )
        rc = 0 if ok else 1
        _append_lint_telemetry(
            args.telemetry_office,
            "lint_skill_package:all",
            rc,
            int((time.perf_counter() - t0) * 1000),
            f"rejected={','.join(rejected_skills[:5])}" if rejected_skills else None,
            skill_name=Path(args.all_skills).resolve().name,
            log_filename="skill_audit.jsonl",
        )
        sys.exit(rc)
    else:
        if not args.path:
            err_msg = "Thiếu đường dẫn --path <skill_dir> (tránh quét nhầm toàn bộ workspace)."
            if args.json:
                print(json.dumps({"status": "REJECTED", "errors": 1, "error_messages": [err_msg], "error_hint": "Pass --path .agents/skills/<skill_dir>."}, ensure_ascii=False, indent=2))
            else:
                print(f"❌ {err_msg}", file=sys.stderr)
            sys.exit(1)
        target_path = args.path
        linter = SkillLinter(
            target_path,
            strict_v5=args.strict_v5,
            strict_stn=args.strict_stn,
            strict_changelog=args.strict_changelog,
        )
        success = linter.lint_all(quiet=args.json)
        if args.json:
            print(json.dumps(linter.to_dict(), ensure_ascii=False, indent=2))
        rc = 0 if success else 1
        _append_lint_telemetry(
            args.telemetry_office,
            f"lint_skill_package:{Path(target_path).name}",
            rc,
            int((time.perf_counter() - t0) * 1000),
            " | ".join(linter.errors[:2]) if linter.errors else None,
            skill_name=Path(target_path).resolve().name,
        )
        sys.exit(rc)


if __name__ == "__main__":
    main()
