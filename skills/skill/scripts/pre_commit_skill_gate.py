#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pre_commit_skill_gate.py — Pre-commit Skill & Agent Gate
Chốt chặn cơ học trước khi commit:
- Kiểm tra tệp SKILL.md / JD.md qua lint_skill_package.py (--strict-v5 khi bật cờ).
- Kiểm tra AGENTS.md <= 8,192 bytes (8 KB).
- Kiểm tra UTF-8 thuần, không BOM, không mojibake, không lộ API key/token plaintext.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCRIPT_DIR = Path(__file__).resolve().parent
LINTER_PATH = SCRIPT_DIR / "lint_skill_package.py"

SECRET_PATTERNS = [
    (r"lin_api_[A-Za-z0-9]{15,}", "Linear API Key plaintext"),
    (r"sbp_[A-Za-z0-9]{20,}", "Supabase PAT plaintext"),
    (r"AQ\.[A-Za-z0-9_-]{20,}", "Google Stitch/Cloud Key plaintext"),
    (r"sk-proj-[A-Za-z0-9_-]{20,}", "OpenAI Project Key plaintext"),
    (r"ghp_[A-Za-z0-9]{20,}", "GitHub PAT plaintext"),
    (r"apify_api_[A-Za-z0-9]{15,}", "Apify API Token plaintext"),
    (r"\b\d{8,12}:AA[A-Za-z0-9_-]{25,}\b", "Telegram Bot Token plaintext"),
    (r"tvly-(?:dev|prod)-[A-Za-z0-9_-]{16,}", "Tavily API Key plaintext"),
    (r"Authorization:\s*Bearer\s+[A-Za-z0-9._-]{20,}", "Bearer Token plaintext"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "Private Key PEM header"),
]

MOJIBAKE_MARKERS = ("\ufffd", "â€”", "â€“", "â€™", "â€œ", "Ã—")


def check_utf8_and_secrets(file_path: Path) -> List[str]:
    errs: List[str] = []
    if not file_path.is_file():
        return errs
    raw = file_path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf") and file_path.suffix.lower() in (".md", ".py", ".json", ".txt", ".yaml", ".yml"):
        errs.append(f"UTF-8 BOM detected: {file_path}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        errs.append(f"Invalid UTF-8 in {file_path}: {e}")
        return errs

    if file_path.suffix.lower() in (".md", ".txt"):
        for mk in MOJIBAKE_MARKERS:
            if mk in text:
                errs.append(f"Mojibake marker {repr(mk)} in {file_path}")
                break

    if file_path.name != "pre_commit_skill_gate.py" and "tests" not in file_path.parts:
        for pat, label in SECRET_PATTERNS:
            if re.search(pat, text):
                errs.append(f"Secret leak risk ({label}) in {file_path}")
    return errs


def get_staged_files(repo_root: Path) -> List[Path]:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git diff --cached failed (rc={proc.returncode}): {proc.stderr.strip()}")
    return [(repo_root / line.strip()).resolve() for line in proc.stdout.splitlines() if line.strip()]


def get_staged_deleted_files(repo_root: Path) -> List[Path]:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "diff", "--cached", "--name-only", "--diff-filter=D"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git diff --cached (D) failed (rc={proc.returncode}): {proc.stderr.strip()}")
    return [(repo_root / line.strip()).resolve() for line in proc.stdout.splitlines() if line.strip()]


def validate_files(files: List[Path], strict_v5: bool = False, deleted_files: List[Path] | None = None) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    checked_skills: set[Path] = set()
    checked_jds: set[Path] = set()

    for df in deleted_files or []:
        df_posix = df.as_posix()
        if any(seg in df_posix for seg in ("/.agents/skills/", "/skills/", "/shared_skills/", "/offices/", "/AGENTS.md")):
            errors.append(f"[0-Delete Guard] Cấm xóa cứng tệp hệ thống khi commit: {df}")

    for f in files:
        if not f.exists():
            continue
        errors.extend(check_utf8_and_secrets(f))

        try:
            parts = f.resolve().parts
            for i in range(len(parts) - 2):
                is_legacy_root = parts[i] == ".agents" and parts[i + 1] == "skills"
                is_vault_root = parts[i] == "shared_skills"
                if is_legacy_root or is_vault_root:
                    cand_skill = Path(*parts[: i + 3])
                    if (cand_skill / "SKILL.md").is_file():
                        checked_skills.add(cand_skill)
                    if len(parts) > i + 4 and parts[i + 3] == "subskills" and parts[i + 4] != "skill-creator":
                        cand_subskill = Path(*parts[: i + 5])
                        if (cand_subskill / "SKILL.md").is_file() and not (cand_subskill / "UPSTREAM_VENDOR").is_file():
                            checked_skills.add(cand_subskill)
                    break
        except Exception:
            pass

        if f.name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
            size = f.stat().st_size
            if size > 8192:
                errors.append(f"{f.name} exceeds 8 KB cap ({size} bytes): {f}")
            elif size > 6144:
                warnings.append(f"{f.name} approaches 8 KB cap ({size} > 6144 bytes): {f}")
        elif f.name == "SKILL.md":
            checked_skills.add(f.parent)
        elif f.name == "JD.md":
            checked_jds.add(f)

    # Dynamic import from sibling lint_skill_package.py (0-subprocess speed)
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import lint_skill_package as lsp

    for sdir in sorted(checked_skills):
        linter = lsp.SkillLinter(str(sdir), strict_v5=strict_v5)
        linter.check_skill_md_exists()
        linter.check_yaml_frontmatter()
        linter.check_aaif_and_gotchas_standard()
        linter.check_line_budget()
        linter.check_xml_structure()
        linter.check_relative_links()
        linter.check_directory_depth()
        linter.check_security_and_anti_patterns()
        linter.check_hardcoded_paths_and_portability()
        linter.check_ssot_no_duplicate_roots()
        linter.check_stn_description_and_utf8()
        linter.check_office_gateway_v5()
        linter.check_cli_commands_and_scripts()
        linter.check_four_layer_anatomy()
        linter.check_six_aspects_hygiene()
        for err in linter.errors:
            errors.append(f"[{sdir.name}] {err}")

    for jd in sorted(checked_jds):
        jdl = lsp.AgentJDLinter(str(jd), strict_v5=strict_v5)
        ok = jdl.lint_all(quiet=True)
        if not ok or jdl.errors:
            for err in jdl.errors:
                errors.append(f"[{jd.parent.name}/JD.md] {err}")

    passed = len(errors) == 0
    payload: Dict[str, Any] = {
        "passed": passed,
        "files_checked": len(files),
        "skills_checked": [p.name for p in sorted(checked_skills)],
        "jds_checked": [str(p) for p in sorted(checked_jds)],
        "warnings": warnings,
        "errors": errors,
    }
    if not passed:
        payload["error"] = f"pre_commit_skill_gate blocked commit with {len(errors)} error(s)."
        payload["error_hint"] = (
            "Fix the listed errors (UTF-8/secrets/0-Delete/lint_skill_package --strict-v5) "
            "and re-run pre_commit_skill_gate.py --staged --strict-v5 --json."
        )
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-commit mechanical gate for Skills, JD.md & AGENTS.md")
    parser.add_argument("--files", nargs="*", default=None, help="Explicit files to validate")
    parser.add_argument("--staged", action="store_true", help="Read staged files from git diff --cached")
    parser.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[4]), help="Repository root")
    parser.add_argument("--strict-v5", action="store_true", help="Fail on v5.0 / S.T.N. / gateway violations")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    deleted_files: List[Path] = []
    if args.files:
        files = [Path(f).resolve() for f in args.files]
    elif args.staged:
        try:
            files = get_staged_files(repo_root)
            deleted_files = get_staged_deleted_files(repo_root)
        except RuntimeError as exc:
            if args.json:
                print(json.dumps({
                    "passed": False,
                    "error": str(exc),
                    "error_hint": "Run inside a valid git repository or pass --files <paths> explicitly.",
                }, ensure_ascii=False, indent=2))
            else:
                print(f"pre_commit_skill_gate: FAIL ({exc})", file=sys.stderr)
            return 1
    else:
        files = [repo_root / ".agents" / "AGENTS.md"]

    result = validate_files(files, strict_v5=args.strict_v5, deleted_files=deleted_files)
    # Stage 3.5 — SSOT Cross-Project Hardcode Guard (0-Token, added lines on --staged)
    guard_cfg = SCRIPT_DIR.parent / "config" / "ssot_boundaries.json"
    if guard_cfg.is_file():
        import ssot_leak_guard as slg  # noqa: E402
        if args.staged:
            g_res = slg.run_guard(workspace=repo_root, config_path=guard_cfg, staged_diff=True)
        else:
            g_res = slg.run_guard(workspace=repo_root, config_path=guard_cfg, paths=[str(f) for f in files])
        result["ssot_leak_violations_count"] = g_res["violations_count"]
        for item in g_res.get("findings", []):
            result["errors"].append(
                f"[SSOT Boundary] {item['file']}:L{item['line']} ghi cứng '{item['matched']}' ({item['project_id']}). "
                f"Gợi ý: {item['suggested_fix']}"
            )
        if result["errors"]:
            result["passed"] = False
            result["error"] = f"pre_commit_skill_gate blocked commit with {len(result['errors'])} error(s)."
            result["error_hint"] = (
                "Fix the listed errors (UTF-8/secrets/0-Delete/SSOT Boundary/lint_skill_package --strict-v5) "
                "and re-run pre_commit_skill_gate.py --staged --strict-v5 --json."
            )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"pre_commit_skill_gate: {status} ({result['files_checked']} files, {len(result['errors'])} errors)")
        for e in result["errors"]:
            print(f"  - {e}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
