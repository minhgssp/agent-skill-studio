#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency safety verifier: zero leaks, zero broken relative links, zero cache/env artifacts."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_ROOT = Path(__file__).resolve().parents[1]
TEXT_EXTS = {".md", ".py", ".json", ".svg", ".txt", ".yml", ".yaml", ".toml"}
FORBIDDEN_DIRS = {"__pycache__", ".pytest_cache", ".venv", "venv", "node_modules"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".local", ".pem", ".key"}

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
ALLOWED_EMAIL_DOMAINS = ("example.com", "users.noreply.github.com")

# Build patterns strictly excluding this script itself from self-matching
LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("personal_name", re.compile(r"hoangducminh", re.I)),
    ("internal_workspace", re.compile(r"commandcenter", re.I)),
    ("windows_user_path", re.compile(r"C:\\Users\\|C:/Users/", re.I)),
    ("private_ip", re.compile(r"\b(?:100\.108\.\d+\.\d+|192\.168\.\d+\.\d+)\b")),
    ("internal_ops_dir", re.compile(r"01_OPERATION|Agent_Offices|Skills_Vault|Office_CEO", re.I)),
    ("internal_sprints", re.compile(r"SPRINTS/|SP26\d+|SP_26\d+", re.I)),
    ("internal_props", re.compile(r"\bPROP-26\d+-\d+\b", re.I)),
    ("internal_projects", re.compile(r"New Way Edu|\bNWE\b|Topoloom|Cò Đi Học|Cô Jolie|Bác Cú|Hải Đăng|ZaloMama|ZaloCommander|ZaloBridge", re.I)),
    ("internal_hosts", re.compile(r"Mac Mini|Lenovo|\bAcer\b|Tailscale", re.I)),
    ("internal_catalog", re.compile(r"rm_workforce_catalog|15_Agentic_AI_Engineering_OS", re.I)),
    ("internal_skills", re.compile(r"fac-zalo|fac-email|fac-fb|fac-writing|fac-content|fac-slide|fac-courseware|tdtdcty", re.I)),
    ("internal_agent_codes", re.compile(r"\bA-04\.5\b|\bA-04\b|\bA-01\b|\bA-06\b|@AI_", re.I)),
    ("proprietary_license", re.compile(r"Proprietary\s*-\s*Command\s*Center", re.I)),
    ("internal_slash_skillos", re.compile(r"/skillos\b", re.I)),
    ("internal_scripts", re.compile(r"cc_root_resolver|cc_skill_ctl|skill_adapter_sync|verify_platform_adapters|extract_transcript_routing|cc_routing_cases|catalog_tier1", re.I)),
    ("real_github_token", re.compile(r"\b(?:ghp|gho)_[A-Za-z0-9]{20,}\b")),
    ("real_google_key", re.compile(r"\bAIza[A-Za-z0-9_-]{20,}\b")),
    ("real_aws_key", re.compile(r"\bAKIA[A-Z0-9]{16}\b")),
    ("real_bearer_token", re.compile(r"Bearer\s+[A-Za-z0-9._-]{25,}")),
    ("real_file_uri", re.compile(r"file:///[a-zA-Z]:[/\\][^\s\"'<>`)]+|file:///workspace/", re.I)),
]


def verify(root: Path) -> dict[str, Any]:
    leak_hits: list[str] = []
    broken_links: list[str] = []
    forbidden_files: list[str] = []
    files_checked = 0

    for p in sorted(root.rglob("*")):
        rel_parts = p.relative_to(root).parts
        if ".git" in rel_parts:
            continue
        if any(part in FORBIDDEN_DIRS for part in rel_parts):
            forbidden_files.append(p.relative_to(root).as_posix())
            continue
        if not p.is_file():
            continue
        if p.name == ".env" or p.name.startswith(".env.") or p.suffix.lower() in FORBIDDEN_SUFFIXES:
            forbidden_files.append(p.relative_to(root).as_posix())
            continue
        if p.suffix.lower() not in TEXT_EXTS:
            continue

        rel = p.relative_to(root).as_posix()
        if rel == "scripts/verify_public_safety.py":
            continue

        files_checked += 1
        txt = p.read_text(encoding="utf-8", errors="replace")

        for label, pat in LEAK_PATTERNS:
            for i, line in enumerate(txt.splitlines(), 1):
                if label == "real_file_uri" and rel == "skills/skill/scripts/tests/test_ssot_leak_guard.py":
                    continue
                if pat.search(line):
                    leak_hits.append(f"{rel}:L{i} [{label}] {line.strip()[:120]}")

        for i, line in enumerate(txt.splitlines(), 1):
            for em in EMAIL_RE.findall(line):
                domain = em.split("@", 1)[1].lower()
                if not any(domain == d or domain.endswith("." + d) for d in ALLOWED_EMAIL_DOMAINS):
                    leak_hits.append(f"{rel}:L{i} [email] {em}")

        if p.suffix.lower() == ".md":
            no_code = re.sub(r"```.*?```", "", txt, flags=re.S)
            no_code = re.sub(r"`[^`\n]+`", "", no_code)
            for m in MD_LINK_RE.finditer(no_code):
                raw = m.group(1).strip().split()[0]
                if raw.startswith(("http://", "https://", "mailto:", "#", "<")):
                    continue
                path_part = raw.split("#")[0]
                if not path_part:
                    continue
                resolved = (p.parent / path_part).resolve()
                if not resolved.exists():
                    broken_links.append(f"{rel} -> {raw}")

    return {
        "passed": not leak_hits and not broken_links and not forbidden_files,
        "root": str(root),
        "files_checked": files_checked,
        "leak_hits": leak_hits,
        "broken_links": broken_links,
        "forbidden_files": forbidden_files,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify public repo safety, links, and cleanliness.")
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    res = verify(args.root.resolve())
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if res["passed"] else "FAIL"
        print(
            f"[{status}] checked={res['files_checked']} leaks={len(res['leak_hits'])} "
            f"broken_links={len(res['broken_links'])} forbidden={len(res['forbidden_files'])}"
        )
        for item in res["leak_hits"][:30]:
            print("  LEAK:", item)
        for item in res["broken_links"][:30]:
            print("  BROKEN_LINK:", item)
        for item in res["forbidden_files"][:30]:
            print("  FORBIDDEN:", item)
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
