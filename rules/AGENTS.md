# Agent Skill Studio Runtime Guardrail

- Read `skills/ai4all/SKILL.md` for architecture design/diagnosis requests (`blueprint`, `diagnose`, `optimize`, `explain`).
- Read `skills/skill/SKILL.md` before creating, upgrading, reflecting on, or auditing skills and agents.
- Hard stops: default `--dry-run` on `init_skill.py`; keep `SKILL.md` links 100% relative; never embed secrets or local user paths in skill packages; never bypass `lint_skill_package.py --strict-v5` or `verify_public_safety.py`.
