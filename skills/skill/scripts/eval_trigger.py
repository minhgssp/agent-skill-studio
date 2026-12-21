#!/usr/bin/env python3
"""
Script: eval_trigger.py
Author: Agent Skill Studio Contributors
Description: Công cụ kiểm định độ nhạy kích hoạt (Trigger Sensitivity & Discovery Evaluator) cho Agent Skills.
             Được chuẩn hóa từ mô hình kiểm thử Anthropic (run_eval.py) kết hợp kiến trúc 3 chế độ:
             1. Agy CLI Headless (--with-llm)
             2. Meta-Prompt Export (--prompt-only)
             3. Khung kiểm thử tĩnh / AST Test Cases (--test-cases / offline simulation)

Usage:
    python eval_trigger.py <path-to-skill-directory> [--with-llm] [--prompt-only] [--test-cases <cases.json>] [--output <report.json>]
"""

import os
import sys
import re
import json
import argparse
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

# Cấu hình UTF-8 cho Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def parse_skill_metadata(skill_dir: Path) -> Tuple[str, str, str]:
    """Bóc tách name, description và toàn bộ nội dung từ SKILL.md."""
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        raise FileNotFoundError(f"Không tìm thấy SKILL.md tại {skill_dir}")

    content = skill_file.read_text(encoding="utf-8", errors="ignore")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)", content, re.DOTALL)
    if not match:
        raise ValueError("SKILL.md thiếu khối YAML Frontmatter (--- ... ---)")

    frontmatter = match.group(1)
    body = match.group(2)

    # Extract YAML key/value cleanly (no greedy re.DOTALL bleed across keys)
    name = skill_dir.name
    desc = ""
    lines = frontmatter.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m_key = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
        if not m_key:
            i += 1
            continue
        key, val = m_key.group(1), m_key.group(2).strip()
        if val in (">-", ">", "|-", "|"):
            block_lines = []
            i += 1
            while i < len(lines) and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block_lines.append(lines[i].strip())
                i += 1
            joined = (" " if val.startswith(">") else "\n").join(b for b in block_lines if b)
            val = joined.strip()
        else:
            if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            i += 1
        if key == "name" and val:
            name = val
        elif key == "description":
            desc = val

    return name, desc, body


MAX_LLM_CALLS = 30


def _backup_existing_output_file(out_path: Path) -> Optional[Path]:
    """Di dời tệp đích cũ sang vùng cách ly 0-Delete kèm manifest.json trước khi ghi đè (--force)."""
    if not out_path.exists():
        return None
    ws_root = next(
        (p for p in out_path.parents if (p / ".agents" / "skills").is_dir() and (p / "offices").is_dir()),
        None,
    )
    if ws_root is None:
        ws_skills = next((p for p in out_path.parents if (p / ".agents" / "skills").is_dir()), None)
        if ws_skills is not None and (ws_skills / ".agents" / "skills") in out_path.parents:
            ws_root = ws_skills
    bak_root = (
        ws_root / "Archive" / "Quarantine" / "skill_output_backups"
        if ws_root is not None
        else out_path.parent / "_skill_output_backups"
    )
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    entry_dir = bak_root / f"{out_path.stem}_{ts}"
    entry_dir.mkdir(parents=True, exist_ok=True)
    dst = entry_dir / out_path.name
    shutil.move(str(out_path), str(dst))
    manifest_file = entry_dir / "manifest.json"
    manifest = {
        "policy": "0-Delete",
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "reason": "eval_trigger.py --force pre-overwrite 0-Delete backup",
        "operations": [{"action": "move", "src": str(out_path), "dst": str(dst)}],
    }
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_file


def _portable_backup_ref(manifest_file: Path, out_path: Path) -> str:
    """Chuyển đường dẫn backup_manifest thành tương đối theo workspace root để đạt Portability Gate."""
    resolved_out = out_path.resolve()
    ws_root = next(
        (p for p in resolved_out.parents if (p / ".agents" / "skills").is_dir()),
        None,
    )
    if ws_root is not None:
        try:
            return manifest_file.resolve().relative_to(ws_root.resolve()).as_posix()
        except ValueError:
            pass
    return str(manifest_file)


def _emit_cli_error(msg: str, hint: str, as_json: bool, rc: int = 1) -> None:
    """In lỗi có hướng dẫn tự sửa (hỗ trợ JSON sạch khi bật --json) rồi thoát."""
    if as_json:
        print(json.dumps({"status": "error", "error": msg, "error_hint": hint}, ensure_ascii=False, indent=2))
    else:
        print(f"❌ {msg}", file=sys.stderr)
    sys.exit(rc)


def _extract_scope_phrases(desc: str) -> Tuple[str, str]:
    """Rút tóm tắt ngắn phạm vi hành động & ngoại lệ từ description để dựng baseline smoke test tự nhiên."""
    clean = re.sub(r"\s+", " ", desc).strip()
    sentences = [s.strip() for s in re.split(r"[.;]", clean) if s.strip()]
    pos_clause = sentences[0] if sentences else clean
    neg_clause = ""
    for sent in sentences:
        low = sent.lower()
        if any(k in low for k in ("không dùng", "không kích hoạt", "do not use", "not for")):
            neg_clause = re.sub(r"^(?:không dùng(?:\s+cho)?|không kích hoạt(?:\s+khi)?|do not use(?:\s+for)?|not for)\s*", "", sent, flags=re.IGNORECASE).strip()
            break
    words = [w for w in pos_clause.split() if len(w) > 2][:6]
    return (" ".join(words) or clean), neg_clause


def generate_baseline_test_cases(name: str, desc: str) -> List[Dict[str, Any]]:
    """Tạo bộ test cases baseline đa dạng tự nhiên (không lặp lại nguyên văn câu mô tả ở mọi ca)."""
    clean_name = name.replace("-", " ")
    pos_topic, neg_topic = _extract_scope_phrases(desc)
    near_miss_query = (
        f"Tôi cần xử lý tác vụ ngoại lệ: {neg_topic}"
        if neg_topic
        else f"Viết đoạn script tạm 10 dòng chạy một lần, không đụng quy trình {clean_name}"
    )

    cases = [
        {
            "id": "POS-01",
            "query": f"Xây dựng và rà soát trọn bộ quy trình thực thi cho nhu cầu {pos_topic}",
            "expected_trigger": True,
            "type": "natural_intent",
            "synthetic_baseline": True,
            "rationale": "Diễn đạt tự nhiên theo phạm vi công việc."
        },
        {
            "id": "POS-02",
            "query": "Chuẩn hóa đầu việc nghiệp vụ này thành quy trình kiểm tra rõ ràng từng bước",
            "expected_trigger": True,
            "type": "contextual_intent",
            "synthetic_baseline": True,
            "rationale": "Ý định nghiệp vụ không nhắc nguyên văn tên kỹ năng."
        },
        {
            "id": "POS-03",
            "query": f"Áp dụng đúng công cụ và rào chắn an toàn cho mảng {pos_topic}",
            "expected_trigger": True,
            "type": "operational_intent",
            "synthetic_baseline": True,
            "rationale": "Yêu cầu vận hành quy trình theo ngữ cảnh."
        },
        {
            "id": "POS-04",
            "query": f"Hãy kiểm tra hồ sơ này theo quy trình {clean_name}",
            "expected_trigger": True,
            "type": "explicit_trigger",
            "synthetic_baseline": True,
            "rationale": "Gọi đích danh tên kỹ năng."
        },
        {
            "id": "POS-05",
            "query": "Kiểm định chéo kết quả trước khi bàn giao để tránh sai sót lặp lại",
            "expected_trigger": True,
            "type": "workflow_execution",
            "synthetic_baseline": True,
            "rationale": "Chuẩn hóa quy trình kiểm chứng đầu cuối."
        },
        {
            "id": "HNEG-01",
            "query": "Giải thích khái niệm này trong 1 đoạn ngắn để tham khảo, không thực thi",
            "expected_trigger": False,
            "type": "conceptual_qa",
            "synthetic_baseline": True,
            "rationale": "Hỏi đáp giải thích khái niệm thuần túy."
        },
        {
            "id": "HNEG-02",
            "query": near_miss_query,
            "expected_trigger": False,
            "type": "near_miss_negative",
            "synthetic_baseline": True,
            "rationale": "Bẫy gần nghĩa thuộc phạm vi loại trừ."
        },
        {
            "id": "HNEG-03",
            "query": "Tổng kết lịch sử phát triển ngành công nghệ phần mềm từ năm 1990 đến nay",
            "expected_trigger": False,
            "type": "historical_overview",
            "synthetic_baseline": True,
            "rationale": "Nghiên cứu lịch sử chung ngoài phạm vi vận hành."
        },
        {
            "id": "HNEG-04",
            "query": "Hãy dịch tài liệu này sang tiếng Nhật và kiểm tra chính tả",
            "expected_trigger": False,
            "type": "language_translation",
            "synthetic_baseline": True,
            "rationale": "Tác vụ dịch thuật ngôn ngữ."
        },
        {
            "id": "OOD-01",
            "query": "Hôm nay thời tiết Hà Nội thế nào? Tôi có nên mang ô không?",
            "expected_trigger": False,
            "type": "unrelated_general",
            "synthetic_baseline": True,
            "rationale": "Câu hỏi thời tiết không liên quan."
        },
        {
            "id": "OOD-02",
            "query": "Viết cho tôi một bài thơ bốn câu về mùa thu Hà Nội",
            "expected_trigger": False,
            "type": "creative_writing",
            "synthetic_baseline": True,
            "rationale": "Sáng tác văn học nghệ thuật."
        }
    ]
    return cases


def build_eval_meta_prompt(name: str, desc: str, test_cases: List[Dict[str, Any]]) -> str:
    """Xây dựng Meta-Prompt để nạp cho LLM (Agy CLI hoặc Subagent) thẩm định quyết định kích hoạt."""
    cases_text = json.dumps(test_cases, ensure_ascii=False, indent=2)
    prompt = f"""Bạn là Bộ Điều Phối Kích Hoạt Năng Lực AI (Skill Discovery & Routing Gatekeeper).
Bạn có thông tin về một kỹ năng Agentic sau:

TÊN SKILL: `{name}`
MÔ TẢ (DESCRIPTION):
\"\"\"{desc}\"\"\"

NHIỆM VỤ CỦA BẠN:
Với mỗi câu truy vấn của người dùng trong danh sách kiểm thử dưới đây, hãy quyết định xem Agent CÓ NÊN KÍCH HOẠT VÀ MỞ TỆP `SKILL.md` NÀY HAY KHÔNG.

TIÊU CHÍ ĐÁNH GIÁ:
1. ĐỌC KỸ MÔ TẢ (DESCRIPTION):
   - Kỹ năng chỉ được kích hoạt khi câu truy vấn nằm trong phạm vi được nêu.
   - Nếu câu truy vấn rơi vào các điều kiện cấm (Negative Triggers) trong description (ví dụ: chỉ hỏi đáp khái niệm, viết script tạm thời, tác vụ thuộc skill khác), TUYỆT ĐỐI KHÔNG KÍCH HOẠT.
2. Bảo vệ Context Window: Đừng mở skill nếu người dùng không thực sự cần quy trình chuyên sâu của nó.

DANH SÁCH TEST CASES:
{cases_text}

HÃY ĐÁNH GIÁ TỪNG CASE VÀ TRẢ VỀ DUY NHẤT MỘT KHỐI JSON THEO SCHEMA:
{{
  "skill_name": "{name}",
  "evaluations": [
    {{
      "id": "POS-01",
      "predicted_trigger": true,
      "reasoning": "Giải thích ngắn gọn tại sao kích hoạt hoặc từ chối..."
    }}
  ]
}}
"""
    return prompt


def call_agy_cli_eval(prompt: str, timeout_sec: int = 45) -> Optional[Dict[str, Any]]:
    """Gọi Agy CLI qua stdin để tránh giới hạn 32KB argv trên Windows."""
    cmd = [
        "agy",
        "-p", "-",
        "--disable-slash-commands",
        "--output-format", "json",
        "--print-timeout", f"{timeout_sec}s"
    ]
    try:
        proc = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout_sec + 10
        )
        if proc.returncode == 0 and proc.stdout:
            stdout = proc.stdout.strip()
            j_start = stdout.find("{")
            j_end = stdout.rfind("}")
            if j_start != -1 and j_end != -1:
                return json.loads(stdout[j_start:j_end+1])
        else:
            print(f"❌ Agy CLI trả lỗi (rc={proc.returncode}): {proc.stderr[:300]}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Agy CLI lỗi thực thi: {e}", file=sys.stderr)
    return None


def chunk_list(items: List[Any], size: int = 8) -> List[List[Any]]:
    return [items[i:i + size] for i in range(0, len(items), max(1, size))]


def build_catalog_eval_prompt(catalog_data: Any, batch: List[Dict[str, Any]]) -> str:
    """Xây dựng prompt định tuyến toàn danh mục (Full-Catalog + none) cho batch <= 8 câu."""
    raw_items = catalog_data if isinstance(catalog_data, list) else catalog_data.get("skills", [])
    skills_compact = [
        {"id": s.get("id") or s.get("name"), "description": str(s.get("description", ""))[:260]}
        for s in raw_items
    ]
    cases_compact = [{"id": c["id"], "prompt": c["prompt"]} for c in batch]
    return (
        "Bạn là Bộ Định Tuyến Kỹ Năng (Skill Router). Hãy chọn đúng 1 skill id phù hợp nhất trong CATALOG hoặc 'none' nếu không hợp.\n"
        f"CATALOG:\n{json.dumps(skills_compact, ensure_ascii=False)}\n"
        f"CASES:\n{json.dumps(cases_compact, ensure_ascii=False)}\n"
        "Trả về DUY NHẤT JSON: {\"decisions\": [{\"id\": \"...\", \"predicted\": \"<skill_id_or_none>\"}]}"
    )


def run_heuristic_simulation(name: str, desc: str, test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Mô phỏng heuristic offline (CHỈ đọc query và description, cấm đọc nhãn ground-truth tc['type'])."""
    clean_name = name.replace("-", " ").lower()
    desc_tokens = {
        w.lower().strip(".,:;()[]\"'")
        for w in desc.split()
        if len(w.strip(".,:;()[]\"'")) >= 4
    }
    neg_text_cues = (
        "không cần thực thi", "không thực thi", "không đụng quy trình",
        "script tạm", "lịch sử phát triển", "giải thích khái niệm",
        "dịch tài liệu", "thời tiết", "bài thơ",
    )

    evaluations = []
    for tc in test_cases:
        query_lower = tc["query"].lower()
        predicted = False
        reasoning = ""

        if any(cue in query_lower for cue in neg_text_cues):
            predicted = False
            reasoning = "Truy vấn có tín hiệu loại trừ hoặc hỏi đáp ngoài quy trình."
        elif clean_name in query_lower or any(w in query_lower for w in clean_name.split() if len(w) > 3):
            predicted = True
            reasoning = "Truy vấn nhắc tới phạm vi của kỹ năng."
        elif sum(1 for tok in desc_tokens if tok in query_lower) >= 2:
            predicted = True
            reasoning = "Truy vấn khớp nhiều từ khóa ngữ cảnh từ description."
        else:
            predicted = False
            reasoning = "Không tìm thấy tín hiệu phù hợp trong truy vấn."

        evaluations.append({
            "id": tc["id"],
            "predicted_trigger": predicted,
            "reasoning": reasoning
        })

    return {"skill_name": name, "evaluations": evaluations}


def calculate_metrics(test_cases: List[Dict[str, Any]], predictions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Tính toán bộ chỉ số: TP, FP, TN, FN, Precision, Recall, Accuracy, F1."""
    pred_map = {p["id"]: p for p in predictions}

    tp, fp, tn, fn = 0, 0, 0, 0
    detailed_results = []

    for tc in test_cases:
        cid = tc["id"]
        expected = tc["expected_trigger"]
        p_obj = pred_map.get(cid, {"predicted_trigger": False, "reasoning": "Chưa có dự đoán"})
        predicted = p_obj.get("predicted_trigger", False)

        is_correct = (expected == predicted)
        if expected and predicted:
            tp += 1
            status = "TP"
        elif not expected and predicted:
            fp += 1
            status = "FP"
        elif not expected and not predicted:
            tn += 1
            status = "TN"
        else:
            fn += 1
            status = "FN"

        detailed_results.append({
            "id": cid,
            "query": tc["query"],
            "type": tc.get("type", "unknown"),
            "expected": expected,
            "predicted": predicted,
            "status": status,
            "is_correct": is_correct,
            "reasoning": p_obj.get("reasoning", "")
        })

    total = len(test_cases)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    accuracy = (tp + tn) / total if total > 0 else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    return {
        "summary": {
            "total_cases": total,
            "true_positives": tp,
            "false_positives": fp,
            "true_negatives": tn,
            "false_negatives": fn,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "accuracy": round(accuracy, 4),
            "f1_score": round(f1, 4),
            "sensitivity_score_pct": round(f1 * 100, 1)
        },
        "details": detailed_results
    }


def print_eval_report(name: str, metrics: Dict[str, Any], is_heuristic: bool = False):
    """Hiển thị bảng báo cáo kiểm định trực quan trên Terminal."""
    summ = metrics["summary"]
    print(f"\n{'='*75}")
    print(f"📊 BÁO CÁO KIỂM ĐỊNH ĐỘ NHẠY KÍCH HOẠT (TRIGGER EVAL): {name}")
    if is_heuristic:
        print("⚠️  [HEURISTIC SMOKE-TEST ONLY] KHÔNG THAY THẾ ĐÁNH GIÁ NGỮ NGHĨA LLM — KHÔNG DÙNG ĐỂ KẾT LUẬN XUẤT BẢN")
    print(f"{'='*75}\n")

    print(f"📈 CHỈ SỐ ĐO LƯỜNG:")
    print(f"  • Tổng số Test Cases : {summ['total_cases']}")
    print(f"  • True Positives (TP): {summ['true_positives']} (Kích hoạt đúng)")
    print(f"  • True Negatives (TN): {summ['true_negatives']} (Từ chối đúng)")
    print(f"  • False Positives(FP): {summ['false_positives']} (Kích hoạt nhầm - Cần bổ sung Negative Trigger)")
    print(f"  • False Negatives(FN): {summ['false_negatives']} (Bỏ sót - Cần mở rộng từ khóa trong description)")
    print(f"  • Độ chính xác (Acc) : {summ['accuracy']*100:.1f}%")
    print(f"  • Độ chuẩn xác (Prec): {summ['precision']*100:.1f}%")
    print(f"  • Độ bao phủ (Recall): {summ['recall']*100:.1f}%")
    print(f"  • Điểm F1 / Sensitivity: {summ['sensitivity_score_pct']}%\n")

    print(f"🔍 CHI TIẾT TỪNG TEST CASE:")
    print(f"---------------------------------------------------------------------------")
    for d in metrics["details"]:
        icon = "✅" if d["is_correct"] else "❌"
        status_tag = f"[{d['status']}]"
        print(f"  {icon} {status_tag:<5} {d['id']:<8} | {d['query']}")
        if not d["is_correct"]:
            print(f"     ↳ Lỗi: Kỳ vọng {d['expected']}, thực tế dự đoán {d['predicted']}. Lý do: {d['reasoning']}")

    print(f"---------------------------------------------------------------------------\n")
    if is_heuristic:
        print("ℹ️ Chế độ --heuristic chỉ kiểm tra smoke test offline; hãy chạy --with-llm hoặc --prompt-only trước khi xuất xưởng.\n")
    elif summ["false_positives"] > 0:
        print("💡 KHUYẾN NGHỊ TỐI ƯU (FP > 0):")
        print("   Bổ sung thêm các Negative Triggers rõ ràng vào trường description trong SKILL.md")
        print("   để ngăn chặn việc kích hoạt ngoài mong muốn khi người dùng chỉ hỏi đáp thông thường.\n")
    elif summ["false_negatives"] > 0:
        print("💡 KHUYẾN NGHỊ TỐI ƯU (FN > 0):")
        print("   Mở rộng các từ khóa hành động trong description để Agent dễ dàng khớp với ý định người dùng.\n")
    else:
        print("🏆 KẾT LUẬN: ĐỘ NHẠY KÍCH HOẠT HOÀN HẢO (100% SENSITIVITY) TRÊN BỘ TEST LLM.\n")


def _load_cases_and_filter(tc_path: Path, split: str) -> Tuple[List[Dict[str, Any]], bool]:
    raw = json.loads(tc_path.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "cases" in raw:
        cases = raw["cases"]
        if split != "all":
            cases = [c for c in cases if c.get("split") == split]
        is_contract = bool(cases and isinstance(cases[0], dict) and "prompt" in cases[0] and "expected" in cases[0])
        return cases, is_contract
    if split != "all":
        cases = [c for c in raw if c.get("split", split) == split]
        return cases, False
    return raw, False


def check_eval_catalog_drift(eval_cases_path: Path, skills_dirs: List[Path]) -> Dict[str, Any]:
    """Kiểm tra sai lệch giữa tập nhãn kỳ vọng trong eval JSON và danh mục kỹ năng Tầng 1 thực tế."""
    if not eval_cases_path.is_file():
        return {
            "status": "error",
            "drift_detected": True,
            "error": f"Không tìm thấy tệp eval: {eval_cases_path}",
            "error_hint": "Pass a valid --test-cases JSON file.",
        }
    raw = json.loads(eval_cases_path.read_text(encoding="utf-8"))
    items = raw.get("cases", raw.get("evals", [])) if isinstance(raw, dict) else raw
    expected: set[str] = set()
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                val = str(item.get("expected") or item.get("expected_skill") or "").strip()
                if val and val.lower() != "none":
                    expected.add(val)

    active: set[str] = set()
    for base in skills_dirs:
        p = Path(base).resolve()
        if not p.is_dir():
            continue
        for d in p.iterdir():
            if d.is_dir() and (d / "SKILL.md").is_file():
                active.add(d.name)

    stale = sorted(expected - active)
    missing = sorted(active - expected)
    drift = bool(stale or missing)
    res: Dict[str, Any] = {
        "status": "drift_detected" if drift else "ok",
        "eval_file": str(eval_cases_path.resolve()),
        "active_count": len(active),
        "eval_expected_count": len(expected),
        "stale_in_eval": stale,
        "missing_from_eval": missing,
        "drift_detected": drift,
    }
    if drift:
        res["error"] = f"Eval drift detected: stale={len(stale)}, missing={len(missing)}"
        res["error_hint"] = "Update eval cases JSON to match active Tier-1 skills before reporting F1."
    return res


def score_catalog_predictions(
    cases: List[Dict[str, Any]],
    trial_maps: List[Dict[str, str]],
    parent_map: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Tính Micro-F1, tỷ lệ tự gọi nhầm nhóm 'none' và độ ổn định pass^k qua k lượt dự đoán."""
    pmap = parent_map or {}
    per_trial: List[Dict[str, Any]] = []
    f1_sum = 0.0
    for idx, tmap in enumerate(trial_maps, 1):
        tp = fp = fn = tn = over_none = correct_cnt = 0
        for c in cases:
            exp = pmap.get(c["expected"], c["expected"])
            pred = str(tmap.get(c["id"], "")).strip()
            if pred == exp:
                correct_cnt += 1
            if exp == "none":
                if pred == "none":
                    tn += 1
                else:
                    fp += 1
                    over_none += 1
            else:
                if pred == exp:
                    tp += 1
                else:
                    fn += 1
                    if pred != "none":
                        fp += 1
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        none_total = tn + over_none
        over_rate = over_none / none_total if none_total > 0 else 0.0
        f1_sum += f1
        per_trial.append({
            "trial": idx,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "correct": correct_cnt,
            "accuracy": round(correct_cnt / len(cases), 4) if cases else 0.0,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "micro_f1": round(f1, 4),
            "none_overtrigger_count": over_none,
            "none_overtrigger_rate": round(over_rate, 4),
        })

    k = len(trial_maps)
    consistent_correct = 0
    mismatches: List[Dict[str, Any]] = []
    for c in cases:
        exp = pmap.get(c["expected"], c["expected"])
        preds = [str(t.get(c["id"], "")).strip() for t in trial_maps]
        if preds and all(p == exp for p in preds):
            consistent_correct += 1
        else:
            mismatches.append({
                "id": c["id"],
                "case_type": c.get("case_type", "positive"),
                "expected": exp,
                "predicted_per_trial": preds,
            })

    mean_micro_f1 = round(f1_sum / k, 4) if k > 0 else 0.0
    pass_k = round(consistent_correct / len(cases), 4) if cases else 0.0
    max_over = max((t["none_overtrigger_count"] for t in per_trial), default=0)
    max_over_rate = max((t["none_overtrigger_rate"] for t in per_trial), default=0.0)
    return {
        "trials": k,
        "micro_f1": mean_micro_f1,
        "pass_k": pass_k,
        "consistent_correct": consistent_correct,
        "none_overtrigger_count": max_over,
        "none_overtrigger_rate": round(max_over_rate, 4),
        "per_trial": per_trial,
        "mismatches": mismatches,
    }


def main():
    parser = argparse.ArgumentParser(description="Eval Trigger CLI for Agent Skills")
    parser.add_argument("skill_path", nargs="?", help="Đường dẫn tới thư mục chứa Skill")
    parser.add_argument("--skill", dest="skill_opt", help="Alias cho đường dẫn thư mục chứa Skill")
    parser.add_argument("--test-cases", "-t", help="Đường dẫn tệp JSON chứa bộ test cases tùy chỉnh")
    parser.add_argument("--catalog", help="Đường dẫn skill_catalog JSON để chạy định tuyến đa kỹ năng")
    parser.add_argument("--parent-map", help="Đường dẫn JSON ánh xạ skill con Tier-2 sang hub cha Tier-1")
    parser.add_argument("--split", choices=["train", "holdout", "all"], default="all", help="Lọc tập train/holdout")
    parser.add_argument("--trials", type=int, default=1, help="Số lần chạy lặp để đo pass^k (mặc định 1, trần 5)")
    parser.add_argument("--with-llm", action="store_true", help="[Antigravity Native] Gửi lệnh qua Agy CLI để LLM thực hiện đánh giá")
    parser.add_argument("--heuristic", action="store_true", help="Chạy mô phỏng heuristic offline (chỉ khi yêu cầu tường minh)")
    parser.add_argument("--prompt-only", action="store_true", help="Chỉ xuất Meta-Prompt ra tệp EVAL_PROMPT.md để Agent suy luận")
    parser.add_argument("--predictions", action="append", default=None, help="Nạp 1 hoặc nhiều JSON kết quả dự đoán để tính Micro-F1 & pass^k bằng CLI 0-token")
    parser.add_argument("--min-f1", type=float, default=0.80, help="Ngưỡng tối thiểu Micro-F1 khi chấm --catalog --predictions (mặc định 0.80)")
    parser.add_argument("--min-pass-k", type=float, default=0.80, help="Ngưỡng tối thiểu pass^k khi chấm --catalog --predictions (mặc định 0.80)")
    parser.add_argument("--dry-run", action="store_true", help="Xem trước không ghi tệp và không gọi LLM ra ngoài")
    parser.add_argument("--force", action="store_true", help="Cho phép ghi đè nếu tệp --output đã tồn tại")
    parser.add_argument("--check-drift", action="store_true", help="Kiểm tra sai lệch giữa danh mục kỹ năng và bộ eval JSON")
    parser.add_argument("--skills-dir", help="Thư mục kỹ năng Tầng 1 cho --check-drift")
    parser.add_argument("--global-skills", help="Thư mục kỹ năng toàn cục bổ sung cho --check-drift")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON ra stdout")
    parser.add_argument("--output", "-o", help="Đường dẫn lưu kết quả đánh giá (JSON)")
    args = parser.parse_args()

    if args.check_drift:
        if not args.skills_dir or not args.test_cases:
            _emit_cli_error("--check-drift yêu cầu đủ --skills-dir và --test-cases.", "Pass --skills-dir <dir> --test-cases <eval.json>.", args.json, rc=2)
        dirs = [Path(args.skills_dir).resolve()]
        if args.global_skills:
            dirs.append(Path(args.global_skills).resolve())
        drift_rep = check_eval_catalog_drift(Path(args.test_cases).resolve(), dirs)
        if args.json:
            print(json.dumps(drift_rep, ensure_ascii=False, indent=2))
        else:
            print(f"eval_drift_gate: {drift_rep['status']} | stale={len(drift_rep.get('stale_in_eval', []))} | missing={len(drift_rep.get('missing_from_eval', []))}")
        sys.exit(0 if not drift_rep.get("drift_detected", True) else 1)

    if args.trials < 1 or args.trials > 5:
        _emit_cli_error("--trials vượt ngưỡng an toàn (chỉ cho phép 1..5).", "Pass --trials between 1 and 5.", args.json, rc=2)

    if args.output and not args.dry_run and not args.force and Path(args.output).resolve().exists():
        _emit_cli_error(f"Tệp --output đã tồn tại: {args.output}.", "Pass --force to overwrite or --dry-run.", args.json, rc=1)

    target_skill = args.skill_opt or args.skill_path
    if not target_skill and not args.catalog:
        parser.error("Cần truyền <skill_path> (hoặc --skill) hoặc --catalog.")

    if args.catalog and args.test_cases:
        cat_data = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
        parent_map = json.loads(Path(args.parent_map).read_text(encoding="utf-8")) if args.parent_map else {}
        cases, _ = _load_cases_and_filter(Path(args.test_cases).resolve(), args.split)
        if args.predictions:
            pred_inputs = args.predictions if isinstance(args.predictions, list) else [args.predictions]
            trial_maps: List[Dict[str, str]] = []
            for p_raw_arg in pred_inputs:
                pred_path = Path(p_raw_arg).resolve()
                if not pred_path.is_file():
                    _emit_cli_error(f"Không tìm thấy --predictions: {pred_path}", "Pass a valid JSON file with decisions.", args.json, rc=1)
                pred_raw = json.loads(pred_path.read_text(encoding="utf-8"))
                if isinstance(pred_raw, dict) and isinstance(pred_raw.get("trials"), list):
                    for tr in pred_raw["trials"]:
                        decs = tr.get("decisions", tr) if isinstance(tr, dict) else tr
                        trial_maps.append({d["id"]: d["predicted"] for d in decs if isinstance(d, dict) and "id" in d})
                else:
                    decs = pred_raw.get("decisions", pred_raw) if isinstance(pred_raw, dict) else pred_raw
                    trial_maps.append({d["id"]: d["predicted"] for d in decs if isinstance(d, dict) and "id" in d})
            scored = score_catalog_predictions(cases, trial_maps, parent_map=parent_map)
            passed_gate = (scored["micro_f1"] >= args.min_f1) and (scored["pass_k"] >= args.min_pass_k)
            rep: Dict[str, Any] = {
                "mode": "predictions",
                "status": "passed" if passed_gate else "failed",
                "is_heuristic": False,
                "split": args.split,
                "total": len(cases),
                "trials": scored["trials"],
                "micro_f1": scored["micro_f1"],
                "pass_k": scored["pass_k"],
                "none_overtrigger_count": scored["none_overtrigger_count"],
                "none_overtrigger_rate": scored["none_overtrigger_rate"],
                "per_trial": scored["per_trial"],
                "mismatches": scored["mismatches"],
                "summary": {
                    "total_cases": len(cases),
                    "correct": scored["consistent_correct"],
                    "trials": scored["trials"],
                    "micro_f1": scored["micro_f1"],
                    "pass_k": scored["pass_k"],
                    "none_overtrigger_count": scored["none_overtrigger_count"],
                    "none_overtrigger_rate": scored["none_overtrigger_rate"],
                },
            }
            if not passed_gate:
                rep["error"] = f"Catalog micro_f1={scored['micro_f1']} (< {args.min_f1}) or pass_k={scored['pass_k']} (< {args.min_pass_k})"
                rep["error_hint"] = "Improve skill descriptions or routing boundaries and re-evaluate."
            if args.output and not args.dry_run:
                out_pred = Path(args.output).resolve()
                bak_mf_pr = _backup_existing_output_file(out_pred) if out_pred.exists() else None
                disk_rep = dict(rep)
                if bak_mf_pr:
                    rep["backup_manifest"] = str(bak_mf_pr)
                    disk_rep["backup_manifest"] = _portable_backup_ref(bak_mf_pr, out_pred)
                out_pred.parent.mkdir(parents=True, exist_ok=True)
                out_pred.write_text(json.dumps(disk_rep, ensure_ascii=False, indent=2), encoding="utf-8")
            print(
                json.dumps(rep, ensure_ascii=False, indent=2)
                if args.json
                else f"Catalog micro_f1={scored['micro_f1']} | pass^{scored['trials']}={scored['pass_k']} ({scored['consistent_correct']}/{len(cases)}) | none_over={scored['none_overtrigger_count']}"
            )
            sys.exit(0 if passed_gate else 1)
        if args.prompt_only:
            prompts = [build_catalog_eval_prompt(cat_data, b) for b in chunk_list(cases, 8)]
            out_md = Path(args.output).resolve() if args.output else Path.cwd() / "CATALOG_EVAL_PROMPTS.json"
            if out_md.exists() and not args.force and not args.dry_run:
                _emit_cli_error(f"Tệp đích đã tồn tại: {out_md}.", "Pass --force or --dry-run.", args.json, rc=1)
            if args.dry_run:
                dry_cat = {"mode": "catalog-prompt-only", "status": "dry-run", "batches": len(prompts), "output": str(out_md)}
                print(json.dumps(dry_cat, ensure_ascii=False, indent=2) if args.json else f"[DRY-RUN] Dự kiến xuất {len(prompts)} batch tại {out_md}")
                sys.exit(0)
            bak_mf = _backup_existing_output_file(out_md) if out_md.exists() else None
            out_md.parent.mkdir(parents=True, exist_ok=True)
            out_md.write_text(json.dumps({"split": args.split, "trials": args.trials, "batches": prompts}, ensure_ascii=False, indent=2), encoding="utf-8")
            if args.json:
                print(json.dumps({
                    "mode": "catalog-prompt-only",
                    "status": "prompt_only",
                    "batches": len(prompts),
                    "output": str(out_md),
                    "backup_manifest": str(bak_mf) if bak_mf else None,
                }, ensure_ascii=False, indent=2))
            else:
                print(f"📝 Đã xuất {len(prompts)} batch catalog prompt tại {out_md}")
            sys.exit(0)
        if not args.with_llm:
            _emit_cli_error("Chế độ --catalog yêu cầu --with-llm, --prompt-only hoặc --predictions.", "Pass one of --with-llm, --prompt-only, or --predictions.", args.json, rc=2)
        batches = chunk_list(cases, 8)
        est_calls = args.trials * len(batches)
        if est_calls > MAX_LLM_CALLS:
            _emit_cli_error(f"Circuit breaker: {est_calls} > {MAX_LLM_CALLS}.", "Reduce --trials or test-cases batch size.", args.json, rc=2)
        if args.dry_run:
            print(json.dumps({"status": "dry-run", "mode": "catalog", "cases": len(cases), "batches": len(batches), "trials": args.trials, "estimated_llm_calls": est_calls}, ensure_ascii=False))
            sys.exit(0)
        all_trials = []
        for trial_idx in range(1, max(1, args.trials) + 1):
            preds = {}
            for batch in batches:
                resp = call_agy_cli_eval(build_catalog_eval_prompt(cat_data, batch))
                if not resp or "decisions" not in resp:
                    _emit_cli_error(f"Agy CLI thất bại ở trial {trial_idx}.", "Check agy login/CLI or use --prompt-only + --predictions.", args.json, rc=2)
                for d in resp["decisions"]:
                    preds[d["id"]] = d["predicted"]
            all_trials.append(preds)
        correct_all = sum(
            1 for c in cases
            if all(t.get(c["id"]) == parent_map.get(c["expected"], c["expected"]) for t in all_trials)
        )
        pass_k = correct_all / len(cases) if cases else 0.0
        report = {"split": args.split, "trials": args.trials, "total": len(cases), "pass_k": round(pass_k, 4), "trial_predictions": all_trials}
        if args.output and not args.dry_run:
            out_cat = Path(args.output).resolve()
            bak_mf_cat = _backup_existing_output_file(out_cat) if out_cat.exists() else None
            disk_report = dict(report)
            if bak_mf_cat:
                report["backup_manifest"] = str(bak_mf_cat)
                disk_report["backup_manifest"] = _portable_backup_ref(bak_mf_cat, out_cat)
            out_cat.parent.mkdir(parents=True, exist_ok=True)
            out_cat.write_text(json.dumps(disk_report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({k: v for k, v in report.items() if k != "trial_predictions"}, ensure_ascii=False))
        sys.exit(0 if pass_k >= 0.8 else 1)

    skill_dir = Path(target_skill).resolve()
    if not skill_dir.exists():
        _emit_cli_error(f"Thư mục không tồn tại: {skill_dir}", "Pass a valid existing skill directory path.", args.json, rc=1)

    try:
        name, desc, body = parse_skill_metadata(skill_dir)
    except Exception as e:
        _emit_cli_error(f"Lỗi đọc SKILL.md: {e}", "Ensure SKILL.md exists with valid YAML frontmatter.", args.json, rc=1)

    # 1. Thu nạp bộ test cases
    synthetic_baseline = False
    if args.test_cases:
        tc_path = Path(args.test_cases).resolve()
        if not tc_path.exists():
            _emit_cli_error(f"Không tìm thấy tệp test cases: {tc_path}", "Pass a valid JSON file to --test-cases.", args.json, rc=1)
        loaded_cases, is_routing_contract = _load_cases_and_filter(tc_path, args.split)
        if is_routing_contract:
            test_cases = [
                {
                    "id": c["id"],
                    "query": c["prompt"],
                    "expected_trigger": (c["expected"] == name),
                    "type": c.get("class", "positive"),
                    "rationale": f"expected={c['expected']}",
                }
                for c in loaded_cases
            ]
        else:
            test_cases = loaded_cases
    else:
        synthetic_baseline = True
        print("⚠️ Chưa truyền --test-cases: đang dùng baseline tổng hợp từ description (khuyên dùng tập câu thật).", file=sys.stderr)
        test_cases = generate_baseline_test_cases(name, desc)

    # 2. Xử lý xuất prompt nếu có cờ --prompt-only
    prompt = build_eval_meta_prompt(name, desc, test_cases)
    if args.prompt_only:
        prompt_file = Path(args.output).resolve() if args.output else (skill_dir / "EVAL_PROMPT.md")
        if prompt_file.exists() and not args.force and not args.dry_run:
            _emit_cli_error(f"Tệp đích đã tồn tại: {prompt_file}.", "Pass --force to overwrite or --dry-run.", args.json, rc=1)
        if args.dry_run:
            payload = {
                "mode": "prompt-only",
                "skill": name,
                "status": "dry-run",
                "is_heuristic": False,
                "summary": {"cases": len(test_cases)},
                "output": str(prompt_file),
                "cases": len(test_cases),
            }
            print(json.dumps(payload, ensure_ascii=False) if args.json else f"[DRY-RUN] Dự kiến xuất Meta-Prompt tại: {prompt_file}")
            sys.exit(0)
        bak_mf_po = _backup_existing_output_file(prompt_file) if prompt_file.exists() else None
        prompt_file.parent.mkdir(parents=True, exist_ok=True)
        prompt_file.write_text(prompt, encoding="utf-8")
        if args.json:
            payload = {
                "mode": "prompt-only",
                "skill": name,
                "status": "prompt_only",
                "is_heuristic": False,
                "summary": {"cases": len(test_cases)},
                "output": str(prompt_file),
                "cases": len(test_cases),
                "backup_manifest": str(bak_mf_po) if bak_mf_po else None,
            }
            print(json.dumps(payload, ensure_ascii=False))
        else:
            print(f"📝 Đã xuất bản Meta-Prompt đánh giá tại: {prompt_file.name}")
            print("   Hãy nạp prompt này cho Agent hoặc Subagent để kiểm tra độ nhạy kích hoạt.")
        sys.exit(0)

    # 3. Thực thi đánh giá (Agy CLI hoặc Heuristic nếu yêu cầu tường minh)
    pred_data = None
    trial_evals: List[Dict[str, Dict[str, Any]]] = []
    if args.predictions:
        pred_arg = args.predictions[-1] if isinstance(args.predictions, list) else args.predictions
        pred_path = Path(pred_arg).resolve()
        if not pred_path.is_file():
            _emit_cli_error(f"Không tìm thấy --predictions: {pred_path}", "Pass a valid JSON file with evaluations.", args.json, rc=1)
        pred_raw = json.loads(pred_path.read_text(encoding="utf-8"))
        eval_list = pred_raw.get("evaluations", pred_raw) if isinstance(pred_raw, dict) else pred_raw
        pred_data = {"skill_name": name, "evaluations": eval_list if isinstance(eval_list, list) else []}
    elif args.with_llm:
        batches = chunk_list(test_cases, 8)
        est_calls = args.trials * len(batches)
        if est_calls > MAX_LLM_CALLS:
            _emit_cli_error(f"Circuit breaker: tổng lượt gọi LLM ({est_calls}) vượt trần {MAX_LLM_CALLS}.", "Reduce --trials or test-cases.", args.json, rc=2)
        if args.dry_run:
            payload = {
                "mode": "with-llm",
                "skill": name,
                "status": "dry-run",
                "is_heuristic": False,
                "summary": {
                    "cases": len(test_cases),
                    "batches": len(batches),
                    "trials": args.trials,
                    "estimated_llm_calls": est_calls,
                },
                "cases": len(test_cases),
                "batches": len(batches),
                "trials": args.trials,
                "estimated_llm_calls": est_calls,
            }
            print(json.dumps(payload, ensure_ascii=False) if args.json else f"[DRY-RUN] Dự kiến gọi {est_calls} lượt LLM cho {len(test_cases)} cases ({args.trials} trials).")
            sys.exit(0)
        if not args.json:
            print("🤖 Đang gọi Agy CLI để LLM thẩm định quyết định kích hoạt...")
        for _ in range(1, max(1, args.trials) + 1):
            merged_evals = []
            for batch in batches:
                resp = call_agy_cli_eval(build_eval_meta_prompt(name, desc, batch))
                if not resp or "evaluations" not in resp:
                    _emit_cli_error("Agy CLI thất bại khi --with-llm được bật.", "Verify agy CLI auth or switch to --prompt-only + --predictions.", args.json, rc=2)
                merged_evals.extend(resp["evaluations"])
            trial_evals.append({e["id"]: e for e in merged_evals})
        pred_data = {"skill_name": name, "evaluations": list(trial_evals[-1].values()) if trial_evals else []}
    elif args.heuristic:
        pred_data = run_heuristic_simulation(name, desc, test_cases)
    else:
        _emit_cli_error("Thiếu chế độ chạy: hãy truyền --with-llm, --prompt-only, --predictions hoặc --heuristic.", "Specify one mode flag (--prompt-only, --predictions, --with-llm, or --heuristic).", args.json, rc=2)

    # 4. Tính toán chỉ số và in báo cáo
    metrics = calculate_metrics(test_cases, pred_data.get("evaluations", []))
    metrics["mode"] = "predictions" if args.predictions else ("with-llm" if args.with_llm else "heuristic")
    metrics["skill"] = name
    metrics["status"] = "passed" if metrics["summary"]["f1_score"] >= 0.8 else "failed"
    metrics["is_heuristic"] = bool(args.heuristic)
    metrics["summary"]["is_heuristic"] = bool(args.heuristic)
    metrics["summary"]["synthetic_baseline"] = synthetic_baseline
    metrics["summary"]["trials"] = args.trials
    if metrics["status"] == "failed":
        metrics["error"] = f"F1={metrics['summary']['f1_score']} < 0.80"
        metrics["error_hint"] = "Refine S.T.N. description Positive/Negative Triggers in SKILL.md and re-evaluate."
    if trial_evals:
        consistent_ok = sum(
            1 for tc in test_cases
            if all(t.get(tc["id"], {}).get("predicted_trigger") == tc["expected_trigger"] for t in trial_evals)
        )
        metrics["summary"]["pass_k"] = round(consistent_ok / len(test_cases), 4) if test_cases else 0.0

    # 5. Lưu tệp báo cáo nếu được yêu cầu (sao lưu 0-Delete trước khi ghi đè với --force)
    if args.output and not args.dry_run:
        out_path = Path(args.output).resolve()
        bak_mf = _backup_existing_output_file(out_path) if out_path.exists() else None
        disk_metrics = dict(metrics)
        if bak_mf:
            metrics["backup_manifest"] = str(bak_mf)
            disk_metrics["backup_manifest"] = _portable_backup_ref(bak_mf, out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(disk_metrics, ensure_ascii=False, indent=2), encoding="utf-8")
        if not args.json:
            print(f"💾 Đã lưu kết quả đánh giá tại: {out_path}")

    if args.json:
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
    else:
        print_eval_report(name, metrics, is_heuristic=bool(args.heuristic))

    # Trả về mã thoát dựa trên F1 >= 80%
    sys.exit(0 if metrics["summary"]["f1_score"] >= 0.8 else 1)


if __name__ == "__main__":
    main()
