# Agent Skill Studio

[English](README.md) | **Tiếng Việt**

Bộ công cụ **tự chứa, trung lập nền tảng** hợp nhất hai kỹ năng thiết kế và chế tác AI Agent vào cùng một kho công khai:

- **`ai4all`** — **Tư vấn kiến trúc AI Agent** theo hệ khung **AAIF `4x20 | 8-5-5` (`V4.5`)** (đóng gói sẵn offline tại [`docs/framework/`](docs/framework/README.md)).
- **`skill`** — **Chế tác, phản tư và kiểm toán 8 cổng cho Skill/Agent** kèm bộ công cụ dòng lệnh Python `3.12+`, biểu mẫu, bộ đề đánh giá và `4` kỹ năng nhánh.

Sử dụng trực tiếp như một **Antigravity Plugin** (`plugin.json`, `rules/AGENTS.md`) hoặc như bộ kỹ năng **AAIF `agentskills.io` v1.0** cho **Claude Code**, **Codex** và **Cursor**.

---

## Luồng làm việc đầu cuối

```mermaid
flowchart LR
    A["1. Bài toán & Quy mô\n(Lọc Không-AI DC1)"] --> B["2. ai4all\nBóc tách IPO & 4x20 | 8-5-5"]
    B --> C["3. sipoc-agent-architect\nPhân rã 8 trục"]
    C --> D["4. skill (CREATE)\nKhởi tạo bằng init_skill.py"]
    D --> E["5. skill-reflection\nPhản tư 7 lớp & chống học vẹt"]
    E --> F["6. skill-agent-auditor\nKiểm toán 8 cổng + Pytest"]
```

---

## Bản đồ thư mục

| Đường dẫn | Nội dung |
| :--- | :--- |
| [`skills/ai4all/`](skills/ai4all/SKILL.md) | Cố vấn kiến trúc (`blueprint`, `diagnose`, `optimize`, `explain`), sổ tay IPO, biểu mẫu bản thiết kế, ví dụ mẫu và bộ đề kiểm thử kích hoạt |
| [`skills/skill/`](skills/skill/SKILL.md) | Chế tác, nâng cấp, phản tư và kiểm toán 8 cổng kèm bộ lệnh CLI, biểu mẫu, tài liệu tham chiếu và bộ đề đánh giá |
| [`skills/skill/subskills/sipoc-agent-architect/`](skills/skill/subskills/sipoc-agent-architect/SKILL.md) | Kỹ năng nhánh phân rã quy trình 8 trục `S-I-P-O-C-Im-St-Mo` (dùng chung cho cả `ai4all` và `skill`) |
| [`skills/skill/subskills/skill-agent-auditor/`](skills/skill/subskills/skill-agent-auditor/SKILL.md) | Bộ kiểm toán độc lập 8 cổng (`audit_skill_or_agent.py` và luồng kiểm duyệt chéo) |
| [`skills/skill/subskills/skill-reflection/`](skills/skill/subskills/skill-reflection/SKILL.md) | Bộ phản tư 7 lớp / 7 cấp và bảo trì chống học vẹt đề thi |
| [`skills/skill/subskills/skill-creator/`](skills/skill/subskills/skill-creator/SKILL.md) | Thư viện nguồn ngoài (`lint_cruft.py`, `package_skill.py`, `quick_validate.py`) — xem [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) |
| [`docs/framework/`](docs/framework/README.md) | Bộ tài liệu lõi **AAIF `4x20 | 8-5-5` (`V4.5`)** đã làm sạch dữ liệu nội bộ để dùng offline: danh mục trực tiếp, 20 lời khuyên, ma trận 27 nỗi đau, quy trình 6 pha, từ điển thuật ngữ và `solution_catalog.json` |
| [`scripts/verify_public_safety.py`](scripts/verify_public_safety.py) | Cổng kiểm tra tự động bảo đảm 0 rò rỉ dữ liệu nhạy cảm, 0 liên kết gãy và 0 tệp rác |

---

## Bắt đầu nhanh

```bash
git clone https://github.com/minhgssp/agent-skill-studio.git
cd agent-skill-studio

# Khởi tạo khung kỹ năng mới (chế độ xem trước an toàn)
python skills/skill/scripts/init_skill.py my-helper --type skill --domain ops --path ./skills --dry-run --json

# Kiểm tra chuẩn v5.0
python skills/skill/scripts/lint_skill_package.py --path skills/skill --strict-v5
python skills/skill/scripts/lint_skill_package.py --path skills/ai4all --strict-v5

# Kiểm tra an toàn phát hành công khai
python scripts/verify_public_safety.py --json

# Chạy bộ kiểm thử tự động (tách skill-creator để tránh trùng tên module init_skill)
pytest -p no:asyncio skills/skill/scripts/tests skills/skill/subskills/skill-agent-auditor/scripts/tests
pytest -p no:asyncio skills/skill/subskills/skill-creator/scripts/tests
```

---

## Bảo mật & Giấy phép

Toàn bộ dữ liệu cá nhân, đường dẫn máy cục bộ, địa chỉ IP nội bộ, khóa bí mật, mã dự án nội bộ và các bộ dữ liệu nhật ký riêng tư đã được loại bỏ trước khi phát hành. Chi tiết giấy phép song song (`MIT` cho mã nguồn/biểu mẫu/skill, `CC BY-SA 4.0` cho tài liệu lý thuyết trong `docs/framework/`) xem tại [`LICENSE`](LICENSE) và [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
