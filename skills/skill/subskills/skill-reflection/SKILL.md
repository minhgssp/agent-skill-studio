---
name: skill-reflection
version: "5.2.0"
user-invocable: false
license: "MIT"
compatibility: "Python 3.12+, Command Center Agentic OS, AAIF agentskills.io v1.0"
description: "Subskill ẩn phản tư 7 lớp và bảo trì định kỳ Skill/Agent. Dùng khi tự chất vấn thiết kế, nâng cấp hoặc rà lỗi (/skill reflect). Không dùng cho /audit."
argument-hint: "[<target_skill_or_agent_path>] [--mode create|audit|upgrade|maintain]"
metadata:
  cc.version: "5.2.0"
  cc.parent_skill: "skill"
  cc.aspects: "3,7A"
  cc.context: "fork"
---

# `skill-reflection` — Phương Pháp Phản Tư 7 Lớp, 7 Cấp Nâng Cấp & Bảo Trì (`v5.2.0`)

<identity>
Subskill phản tư chủ động trực thuộc [`/skill`](../../SKILL.md) (``skill` builder`). Dùng để tự chất vấn thiết kế dọc theo **Khung 7 Cấp nâng cấp lắp ghép (`1..7B`)**, **3 Nhóm Hành động Vận hành** và **7 lăng kính kiểm soát**, săn bẫy tư duy, phát hiện "giả an toàn" và chạy **bảo trì định kỳ (`--mode maintain`)** trên cả Agent lập trình lẫn phi lập trình. Bổ trợ cho [`skill-agent-auditor`](../skill-agent-auditor/SKILL.md); không thay linter tĩnh, `pytest` hay `/audit` văn bản.
</identity>

<trigger_routing>
## 1. Quy Trình Phản Tư 4 Bước & Chế Độ Bảo Trì (`--mode maintain`)

Khi kích hoạt `/skill reflect` (hoặc bật `with_reflection=true` trong `audit_fanout_workflow.py`), đọc [`01_seven_layer_reflection_framework.md`](references/01_seven_layer_reflection_framework.md) cùng tài liệu gốc [`01_seven_tier_architecture_and_taxonomy.md`](../../references/01_seven_tier_architecture_and_taxonomy.md) và [`11_deterministic_cli_invariants_and_runtime_telemetry.md`](../../references/11_deterministic_cli_invariants_and_runtime_telemetry.md). Với gói có từ `2` script trở lên hoặc nhiều subskill, chạy [`reflection_fanout_workflow.py`](workflows/reflection_fanout_workflow.py) qua `run_workflow` `[Antigravity Native]` (hoặc `invoke_subagent` `[Antigravity Native]` / xuất prompt ngoài Antigravity) tách `2` nhánh độc lập rồi hậu kiểm `--verify-verdicts --min-aspects 2`:

1. **Kiểm 7 Cấp nâng cấp phi tuyến tính (`1..7B`), `S-I-P-O-C-Im-St-Mo` & Ma trận 5 Cấp:** Đối chiếu [`sipoc-agent-architect`](../sipoc-agent-architect/SKILL.md) để bảo đảm mỗi chặng tách rõ `S-I` (nguồn & độ tin cậy), `P` (`Code / LLM / Human` + chốt rõ `Có thể skip role của Human không?`) và `O` (`Ontology / Key` cố định). Chặn đóng gói thừa (đối chứng bằng chọn Model & tối ưu lệnh gốc ở Cấp `1` và bối cảnh/`Index.md` ở Cấp `2`), bảo vệ miễn trừ Cấp `3` thuần lời nói, kiểm **Data Locality + 13 loại đồ nghề + `Plugin` vs `Connector`** ở Cấp `4`, xác định Cấp `5` vs `6` song song (vạch trần "Agent giả danh"), và áp **Bộ lọc 3 Ngưỡng** cho Cấp `7` (`7A`/`7B`).
2. **Quét 7 Lăng Kính, `St/Mo` & 3 Nhóm Hành động Vận hành:** Soi cả `7` lớp xương sống, bảo đảm mọi bước đều gắn bộ mẫu kiểm chuẩn (`St` — Golden Dataset/Eval) và điểm lưu giám sát cố định (`Mo` — DB/JSONL/Dashboard), tách Subagent cho khâu `>= 4` tiêu chí mềm khó chặn bằng code, và rà đủ **Hàng rào 3 lớp + 3 loại cầu chì + Chống lỗi im lặng**.
3. **Săn 7 Lỗi Tư Duy & Kiểm Tra Khả Chuyển:** Tìm bằng chứng thực tế cho ảo giác vỏ sạch, bất biến viết bằng văn xuôi, tự đá bóng tự thổi còi, mù nhật ký vận hành, tự điền số fallback và thiếu nhãn `[Antigravity Native]`.
4. **Xuất Biên Bản 4 Giỏ Hành Động (`--mode maintain` chạy định kỳ):** *(a) Đưa xuống CLI `0`-token / Khóa bằng Code; (b) Tách sang Subagent + Graph/Chain; (c) Vá kiểm thử `tmp_path` / Nhật ký; (d) Bảo trì ngữ cảnh & **Làm sạch Overfitting** (`lint_skill_package.py --audit-overfit`, giữ `D8` tách rời `DC2` hold-out, cắt tỉa luật vá 1 lần về nguyên lý tổng quát, `<= 150` dòng `Memory.md`, `5–7` bẫy `## Gotchas`, đề xuất Luồng 2 từ `cli_telemetry.jsonl`).*
</trigger_routing>

<operating_rules>
## 2. Nguyên Tắc Thực Thi & `## Gotchas`

1. **Bám bằng chứng trên đĩa:** Mọi nhận định phải đối chiếu trực tiếp `SKILL.md`, `JD.md`, `scripts/`, `tests/` và nhật ký vận hành thực tế.
2. **Thích ứng cho Non-Coding Agent:** Khóa `70–80%` thao tác xung quanh bằng CLI và kiểm thử `tmp_path`; cấm dùng Regex cứng thay suy luận ngôn ngữ.

### Gotchas (Các Điểm Hay Sai Khi Phản Tư)
1. **Kết thúc bằng lời khuyên chung chung:** Không chỉ dặn "cần cẩn thận"; phải chỉ rõ cơ chế khóa bằng code, cổng CLI hoặc bài test cụ thể.
2. **Nhầm phạm vi với `/audit`:** `skill-reflection` soi kiến trúc và độ tin cậy của Skill/Agent; thẩm định bài viết, slide hay PDCA thuộc `/audit`.
</operating_rules>
