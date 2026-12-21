# Agent Skill Studio — Host-Agnostic Guide (`AGENTS.md`)

This repository bundles **two complementary AI Agent skills** plus the self-contained **AAIF `4x20 | 8-5-5` (`V4.5`)** core reference docs under `docs/framework/`:

1. **`skills/ai4all/SKILL.md` (`ai4all`)** — *Architecture Advisor*: Designs, diagnoses (`1->N` over 27 pain points), optimizes, and explains AI Agents using IPO decomposition and the `4x20 | 8-5-5` framework (`77` blocks: `D1..D8`, `DC1..DC5`, `P1..P5`).
2. **`skills/skill/SKILL.md` (`skill`)** — *Creator, Reflector & 8-Gate Auditor*: Scaffolds, reflects on, upgrades, and mechanically audits AAIF `agentskills.io`-compatible skills, workflows, and agents.

## Shared Subskills (`skills/skill/subskills/`)

- `sipoc-agent-architect`: 8-axis `S-I-P-O-C-Im-St-Mo` process decomposition (shared by both `ai4all` and `skill`).
- `skill-agent-auditor`: 8-gate mechanical + test + multi-reviewer verification (`audit_skill_or_agent.py`).
- `skill-reflection`: 7-layer / 7-tier design reflection and anti-overfitting maintenance.
- `skill-creator`: Upstream vendor library for `lint_cruft.py`, `package_skill.py`, and quick frontmatter validation.

## Quick Verification Commands

```bash
python scripts/verify_public_safety.py --json
python skills/skill/scripts/lint_skill_package.py --path skills/skill --strict-v5
python skills/skill/scripts/lint_skill_package.py --path skills/ai4all --strict-v5
python skills/skill/scripts/ssot_leak_guard.py --paths README.md README.vi.md AGENTS.md skills/ --json
pytest -p no:asyncio skills/skill/scripts/tests skills/skill/subskills/skill-agent-auditor/scripts/tests
pytest -p no:asyncio skills/skill/subskills/skill-creator/scripts/tests
```

## Boundaries

- Keep all links inside `SKILL.md` relative (zero local drive paths or `file:///` URIs).
- Never commit API keys, tokens, personal emails, or internal company data.
- Always run `--dry-run` first when scaffolding new skills with `init_skill.py`.
