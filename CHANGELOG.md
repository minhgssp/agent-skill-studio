# Changelog

## [1.0.0] - 2026-12-21

### Added
- Initial merged public release combining `ai4all` (`v1.1.0`) and `skill` (`v5.2.0`) into a single self-contained repository.
- Bundled sanitized offline core framework docs under `docs/framework/` (`AAIF 4x20 | 8-5-5 V4.5`).
- Included shared subskills: `sipoc-agent-architect`, `skill-agent-auditor`, `skill-reflection`, and upstream `skill-creator`.
- Added dual Antigravity plugin packaging (`plugin.json`, `rules/AGENTS.md`, `assets/logo.svg`) and host-agnostic `AGENTS.md`.
- Added automated `scripts/verify_public_safety.py` gate and GitHub Actions CI workflow.
- Excluded all private/internal transcripts, company catalogs, internal vault/adapter tools, and sensitive metadata.
