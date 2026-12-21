#!/usr/bin/env python3
"""
Skill Packager - Creates a distributable zip file of a skill folder

Usage:
    python utils/package_skill.py <path/to/skill-folder> [output-directory]

Example:
    python utils/package_skill.py skills/public/my-skill
    python utils/package_skill.py skills/public/my-skill ./dist
"""

import argparse
import fnmatch
import sys
import zipfile
from pathlib import Path

from encoding_utils import configure_utf8_console
from frontmatter_validation import MissingDependencyError
from quick_validate import validate_skill

# Fix Windows console encoding for Unicode output (emojis, arrows)
configure_utf8_console()

# Exclusion patterns (from official Anthropic skill-creator).
# `venv` / `.venv` mirror the existing `node_modules` policy: bundled runtime
# dirs are stripped so packaged skills do not ship per-skill footprints.
# `.env` is excluded to prevent secret leaks; ship `.env.example` instead.
# NOTE: `.env` is an EXACT-MATCH glob — do NOT change to `.env*` or `.env.*`
# or `.env.example` templates will be silently stripped from packaged skills.
EXCLUDE_DIRS = {'__pycache__', 'node_modules', '.git', '.DS_Store',
                'venv', '.venv'}
EXCLUDE_GLOBS = {'*.pyc', '*.pyo', '.DS_Store', '*.egg-info', '.env'}
ROOT_EXCLUDE_DIRS = {'evals'}  # Only excluded at skill root level
_ADVISORY_MARKERS = {'node_modules', 'venv', '.venv'}


def package_skill(skill_path, output_dir=None, dry_run=False, force=False):
    """
    Package a skill folder into a zip file with Hard Invariants (containment, symlink guard, --dry-run, --force).
    """
    skill_path = Path(skill_path).resolve()

    if not skill_path.exists():
        print(f"❌ Error: Skill folder not found: {skill_path}")
        return None

    if not skill_path.is_dir():
        print(f"❌ Error: Path is not a directory: {skill_path}")
        return None

    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        print(f"❌ Error: SKILL.md not found in {skill_path}")
        return None

    print("🔍 Validating skill...")
    try:
        valid, message = validate_skill(skill_path)
    except MissingDependencyError as exc:
        print(f"❌ {exc}")
        return None
    if not valid:
        print(f"❌ Validation failed: {message}")
        print("   Please fix the validation errors before packaging.")
        return None
    print(f"✅ {message}\n")

    skill_name = skill_path.name
    if output_dir:
        output_path = Path(output_dir).resolve()
    else:
        output_path = Path.cwd().resolve()

    if output_path == skill_path or skill_path in output_path.parents:
        print(f"❌ Error: Output directory '{output_path}' must be outside skill folder '{skill_path}'.", file=sys.stderr)
        return None

    zip_filename = output_path / f"{skill_name}.zip"
    if zip_filename.exists() and not force and not dry_run:
        print(f"❌ Error: Target zip already exists: {zip_filename}. Pass --force to overwrite or --dry-run.", file=sys.stderr)
        return None

    files_to_pack = []
    skipped = []
    for file_path in skill_path.rglob('*'):
        if file_path.is_symlink():
            rel_sym = file_path.relative_to(skill_path)
            skipped.append(f"{rel_sym} [symlink]")
            print(f"⚠️  Skipped symlink: {rel_sym}")
            continue
        if file_path.is_file():
            resolved_fp = file_path.resolve()
            if skill_path not in resolved_fp.parents:
                skipped.append(f"{file_path.name} [outside_skill_root]")
                continue
            rel = file_path.relative_to(skill_path)
            parts = rel.parts
            if any(p in EXCLUDE_DIRS for p in parts):
                skipped.append(str(rel))
                continue
            if parts[0] in ROOT_EXCLUDE_DIRS:
                skipped.append(str(rel))
                continue
            if any(fnmatch.fnmatch(file_path.name, g) for g in EXCLUDE_GLOBS):
                skipped.append(str(rel))
                continue
            files_to_pack.append(file_path)

    if dry_run:
        print(f"[DRY-RUN] Would package {len(files_to_pack)} file(s) into {zip_filename}")
        return zip_filename

    output_path.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in files_to_pack:
                arcname = file_path.relative_to(skill_path.parent)
                zipf.write(file_path, arcname)
                print(f"  Added: {arcname}")

            if skipped:
                print(f"\n  Skipped {len(skipped)} file(s): {', '.join(skipped[:5])}"
                      + ("..." if len(skipped) > 5 else ""))
                if any(
                    marker in Path(s).parts
                    for s in skipped
                    for marker in _ADVISORY_MARKERS
                ):
                    print(
                        "\n⚠️  Detected bundled runtime dirs (node_modules/venv/.venv). "
                        "These are stripped from the package. Prefer central-cache "
                        "runners (npx -y, pipx run, uvx) or PEP 723 + `uv run`. "
                        "See references/script-dependency-strategy.md."
                    )

        print(f"\n✅ Successfully packaged skill to: {zip_filename}")
        return zip_filename

    except Exception as e:
        print(f"❌ Error creating zip file: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Package a skill folder into a distributable .zip file.")
    parser.add_argument("skill_path", help="Path to the skill folder")
    parser.add_argument("output_dir", nargs="?", default=None, help="Optional output directory")
    parser.add_argument("--dry-run", action="store_true", help="Preview files without creating zip")
    parser.add_argument("--force", action="store_true", help="Overwrite existing .zip file")
    args = parser.parse_args()

    print(f"📦 Packaging skill: {args.skill_path}")
    if args.output_dir:
        print(f"   Output directory: {args.output_dir}")
    print()

    result = package_skill(args.skill_path, args.output_dir, dry_run=args.dry_run, force=args.force)
    sys.exit(0 if result else 1)


if __name__ == "__main__":
    main()
