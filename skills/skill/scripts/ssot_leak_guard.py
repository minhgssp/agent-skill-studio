#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ssot_leak_guard.py — Lõi cổng gác 0-Token chống ghi cứng phiên bản/số đếm chéo giữa các dự án.

Chế độ hoạt động:
  1. --staged-diff : Chỉ quét các dòng mới thêm/sửa (+) từ `git diff --cached -U0` (chặn phát sinh mới, không bắt lỗi nợ cũ).
  2. --paths ...   : Quét toàn bộ tệp/thư mục chỉ định (dùng cho lint gói skill, rà soát định kỳ, test độc lập).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SCRIPT_PATH = Path(__file__).resolve()
DEFAULT_CONFIG = SCRIPT_PATH.parent.parent / "config" / "ssot_boundaries.json"
DEFAULT_WORKSPACE = SCRIPT_PATH.parents[3]

MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
FILE_URI_RE = re.compile(r"file:///[^\s\)\]>\"']+")
TEXT_EXTS = {
    ".md", ".py", ".json", ".js", ".ts", ".tsx", ".jsx",
    ".html", ".svg", ".mmd", ".lean", ".tmpl", ".txt", ".yaml", ".yml",
}
SKIP_WALK_DIRS = {"__pycache__", ".git", "node_modules", ".venv", "venv", "dist", "build"}


def normalize_rel(path: Path, workspace: Path) -> str:
    try:
        return path.resolve().relative_to(workspace.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    """Convert a simple POSIX glob (supporting `**` and `*`) into a compiled regex."""
    pat = pattern.replace("\\", "/").lstrip("/")
    # Tokenize **/, **, *, ?
    parts: list[str] = []
    i = 0
    n = len(pat)
    while i < n:
        if pat[i : i + 3] == "**/":
            parts.append("(?:.+/)?")
            i += 3
        elif pat[i : i + 2] == "**":
            parts.append(".*")
            i += 2
        elif pat[i] == "*":
            parts.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            parts.append("[^/]")
            i += 1
        else:
            parts.append(re.escape(pat[i]))
            i += 1
    return re.compile("^" + "".join(parts) + "$", re.IGNORECASE)


def match_any_glob(rel_posix: str, globs: list[str]) -> bool:
    rel_clean = rel_posix.replace("\\", "/").lstrip("/")
    return any(glob_to_regex(g).match(rel_clean) for g in globs)


def strip_markdown_link_targets(line: str) -> str:
    """Replace URL/path inside `[text](target)` and bare file URIs so valid links never trigger false positives."""
    cleaned = MD_LINK_RE.sub(r"[\1](<URL>)", line)
    cleaned = FILE_URI_RE.sub("<FILE_URI>", cleaned)
    return cleaned


def scan_numbered_lines(
    rel_posix: str,
    numbered_lines: list[tuple[int, str]],
    config: dict[str, Any],
) -> list[dict[str, Any]]:
    frozen_globs = config.get("frozen_globs", [])
    if match_any_glob(rel_posix, frozen_globs):
        return []

    findings: list[dict[str, Any]] = []
    for proj in config.get("projects", []):
        if match_any_glob(rel_posix, proj.get("owner_roots", [])):
            continue
        compiled = [re.compile(p, re.IGNORECASE) for p in proj.get("guarded_patterns", [])]
        for line_no, raw_line in numbered_lines:
            scrubbed = strip_markdown_link_targets(raw_line)
            for rx in compiled:
                m = rx.search(scrubbed)
                if m:
                    findings.append(
                        {
                            "file": rel_posix,
                            "line": line_no,
                            "project_id": proj.get("id", "UNKNOWN"),
                            "matched": m.group(0),
                            "snippet": raw_line.strip()[:140],
                            "suggested_fix": proj.get("suggested_fix", ""),
                        }
                    )
                    break
    return findings


def parse_unified_zero_diff(diff_text: str) -> dict[str, list[tuple[int, str]]]:
    """Parse `git diff --cached -U0` into `{rel_posix: [(line_no, added_line_text), ...]}`."""
    added_by_file: dict[str, list[tuple[int, str]]] = {}
    current_file: str | None = None
    next_line_no = 0
    in_hunk = False

    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:].strip().replace("\\", "/")
            in_hunk = False
        elif line.startswith("+++ /dev/null"):
            current_file = None
            in_hunk = False
        elif line.startswith("@@ ") and current_file is not None:
            m = hunk_re.match(line)
            if m:
                next_line_no = int(m.group(1))
                in_hunk = True
        elif in_hunk and current_file is not None:
            if line.startswith("+") and not line.startswith("+++ "):
                added_by_file.setdefault(current_file, []).append((next_line_no, line[1:]))
                next_line_no += 1
            elif line.startswith(" "):
                next_line_no += 1
    return added_by_file


def get_staged_added_lines(workspace: Path) -> dict[str, list[tuple[int, str]]]:
    proc = subprocess.run(
        ["git", "-C", str(workspace), "diff", "--cached", "-U0", "--diff-filter=ACM"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git diff --cached failed (rc={proc.returncode}): {proc.stderr.strip()}")
    return parse_unified_zero_diff(proc.stdout)


def iter_target_files(paths: list[str], workspace: Path) -> list[Path]:
    collected: list[Path] = []
    seen: set[Path] = set()
    for raw in paths:
        p = Path(raw)
        if not p.is_absolute():
            p = (workspace / p).resolve()
        else:
            p = p.resolve()
        if not p.exists():
            continue
        if p.is_file():
            if p not in seen and p.suffix.lower() in TEXT_EXTS:
                seen.add(p)
                collected.append(p)
        else:
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = [d for d in dirnames if d not in SKIP_WALK_DIRS]
                for fn in sorted(filenames):
                    fp = (Path(dirpath) / fn).resolve()
                    if fp.suffix.lower() in TEXT_EXTS and fp not in seen:
                        seen.add(fp)
                        collected.append(fp)
    return collected


def run_guard(
    workspace: Path,
    config_path: Path,
    paths: list[str] | None = None,
    staged_diff: bool = False,
) -> dict[str, Any]:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    findings: list[dict[str, Any]] = []
    scanned_files = 0

    if staged_diff:
        added_map = get_staged_added_lines(workspace)
        for rel_posix, numbered in sorted(added_map.items()):
            if Path(rel_posix).suffix.lower() not in TEXT_EXTS:
                continue
            scanned_files += 1
            findings.extend(scan_numbered_lines(rel_posix, numbered, config))
    else:
        target_files = iter_target_files(paths or [], workspace)
        for fp in target_files:
            rel_posix = normalize_rel(fp, workspace)
            scanned_files += 1
            txt = fp.read_text(encoding="utf-8", errors="replace")
            numbered = list(enumerate(txt.splitlines(), 1))
            findings.extend(scan_numbered_lines(rel_posix, numbered, config))

    return {
        "status": "fail" if findings else "pass",
        "mode": "staged-diff" if staged_diff else "paths",
        "workspace": str(workspace),
        "config": str(config_path),
        "scanned_files": scanned_files,
        "violations_count": len(findings),
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SSOT Cross-Project Hardcode Guard (0-Token)")
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--staged-diff", action="store_true", help="Scan only newly added/modified staged lines")
    mode_group.add_argument("--paths", nargs="+", help="Files or directories to scan")
    parser.add_argument("--workspace", default=str(DEFAULT_WORKSPACE), help="Workspace root path")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="Path to ssot_boundaries.json")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    result = run_guard(
        workspace=Path(args.workspace).resolve(),
        config_path=Path(args.config).resolve(),
        paths=args.paths,
        staged_diff=args.staged_diff,
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["violations_count"] == 0:
            print(f"[PASS] ssot_leak_guard ({result['mode']}): scanned {result['scanned_files']} file(s), 0 violation(s).")
        else:
            print(f"[FAIL] ssot_leak_guard ({result['mode']}): {result['violations_count']} cross-project hardcode violation(s):")
            for item in result["findings"]:
                print(
                    f"  - {item['file']}:L{item['line']} [{item['project_id']}] matched {item['matched']!r}\n"
                    f"    Gợi ý: {item['suggested_fix']}"
                )
    return 1 if result["violations_count"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
