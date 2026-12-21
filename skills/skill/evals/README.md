# Skill Trigger Evaluation Datasets (`skills/skill/evals/`)

Public, sanitized routing benchmark included with **Agent Skill Studio**:

- [`skill_self_routing_60_40.json`](skill_self_routing_60_40.json): Balanced `60/40` train/holdout natural-intent dataset testing whether `skills/skill` triggers accurately on skill-design/audit requests and stays quiet on unrelated tasks.

## Quick Check

```bash
python skills/skill/scripts/eval_trigger.py skills/skill --prompt-only --json
python skills/skill/scripts/eval_trigger.py --check-drift --skills-dir skills --test-cases skills/skill/evals/skill_self_routing_60_40.json --json
```
