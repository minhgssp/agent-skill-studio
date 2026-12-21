# Kiểm Thử Kích Hoạt (`Trigger Eval`) cho `/ai4all`

Bộ kiểm thử tại `ai4all_trigger_eval_cases.json` gồm `19` truy vấn tự nhiên (chia `11` luyện / `8` kiểm chứng mù):
- `10` ca dương (`blueprint`, `diagnose`, `optimize`, `explain` trải đều `Solo`, `Nhóm 2–15`, `Doanh nghiệp`).
- `9` ca âm gồm `7` bẫy láng giềng sát biên (`/skill`, general-solution, problem-discovery, software-architecture, factory, document-audit, business-strategy) và `2` ca hỏi đáp `1` lần.

## Lệnh Chạy Chuẩn
```bash
python .agents/skills/skill/scripts/eval_trigger.py .agents/skills/ai4all --test-cases .agents/skills/ai4all/evals/ai4all_trigger_eval_cases.json --prompt-only --output .agents/skills/ai4all/evals/EVAL_PROMPT.md --force --json
python .agents/skills/skill/scripts/eval_trigger.py .agents/skills/ai4all --test-cases .agents/skills/ai4all/evals/ai4all_trigger_eval_cases.json --predictions .agents/skills/ai4all/evals/blind_trigger_predictions.json --json
```
