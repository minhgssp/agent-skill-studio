# -*- coding: utf-8 -*-
"""Unit tests cho ssot_leak_guard.py — bảo vệ ranh giới SSOT không báo oan link và biên bản cũ."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

SKILL_SCRIPTS = Path(__file__).resolve().parents[1]
if str(SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS))

import ssot_leak_guard as guard  # noqa: E402


REAL_BOUNDARIES = Path(__file__).resolve().parents[2] / "config" / "ssot_boundaries.json"


def _copy_config(tmp_path: Path) -> Path:
    cfg = tmp_path / "ssot_boundaries.json"
    cfg.write_text(REAL_BOUNDARIES.read_text(encoding="utf-8"), encoding="utf-8")
    return cfg


def test_catches_cross_project_hardcode_fast(tmp_path: Path) -> None:
    cfg = _copy_config(tmp_path)
    satellite = tmp_path / ".agents" / "skills" / "seniordevops" / "SKILL.md"
    satellite.parent.mkdir(parents=True, exist_ok=True)
    satellite.write_text(
        "# SeniorDevOps\n\nÁp dụng khung 4x20 | 8-5-5 cho mọi dự án.\n",
        encoding="utf-8",
    )

    t0 = time.perf_counter()
    res = guard.run_guard(workspace=tmp_path, config_path=cfg, paths=[str(satellite)])
    elapsed = time.perf_counter() - t0

    assert elapsed < 1.0
    assert res["status"] == "fail"
    assert res["violations_count"] == 1
    finding = res["findings"][0]
    assert finding["line"] == 3
    assert finding["project_id"] == "AAIF-BOK"
    assert "AAIF-BOK" in finding["suggested_fix"]


def test_allows_valid_markdown_link_with_legacy_filename(tmp_path: Path) -> None:
    cfg = _copy_config(tmp_path)
    satellite = tmp_path / ".agents" / "skills" / "seniordevops" / "SKILL.md"
    satellite.parent.mkdir(parents=True, exist_ok=True)
    satellite.write_text(
        "# SeniorDevOps\n\n"
        "Tham khảo chuẩn [AAIF-BOK](../../../docs/framework/SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md).\n"
        "Xem thêm file:///workspace/docs/framework/00_DANH_MUC_CAU_TRUC_LY_THUYET_TRUC_TIEP.md.\n",
        encoding="utf-8",
    )

    res = guard.run_guard(workspace=tmp_path, config_path=cfg, paths=[str(satellite)])
    assert res["status"] == "pass"
    assert res["violations_count"] == 0


def test_allows_owner_root_files(tmp_path: Path) -> None:
    cfg = _copy_config(tmp_path)
    owner_doc = tmp_path / "docs" / "framework" / "demo.md"
    owner_doc.parent.mkdir(parents=True, exist_ok=True)
    owner_doc.write_text(
        "# Spec V4.5\nHệ khung 4x20 | 8-5-5 gồm 279 nút và 702 cạnh.\n",
        encoding="utf-8",
    )

    res = guard.run_guard(workspace=tmp_path, config_path=cfg, paths=[str(owner_doc)])
    assert res["status"] == "pass"
    assert res["violations_count"] == 0


def test_exempts_frozen_history_files(tmp_path: Path) -> None:
    cfg = _copy_config(tmp_path)
    sprint_rep = tmp_path / "Archive" / "old_run" / "report.md"
    sprint_rep.parent.mkdir(parents=True, exist_ok=True)
    sprint_rep.write_text("Biên bản cũ 4x11 | 8-5-5 (270 nút, 658 cạnh).\n", encoding="utf-8")

    changelog = tmp_path / "Notes" / "CHANGELOG.md"
    changelog.parent.mkdir(parents=True, exist_ok=True)
    changelog.write_text("Lịch sử nâng cấp từ AAIF V4.4 lên bản mới.\n", encoding="utf-8")

    res = guard.run_guard(workspace=tmp_path, config_path=cfg, paths=[str(sprint_rep), str(changelog)])
    assert res["status"] == "pass"
    assert res["violations_count"] == 0


def test_allows_generic_aaif_v40_gotchas_heading(tmp_path: Path) -> None:
    cfg = _copy_config(tmp_path)
    other_skill = tmp_path / ".agents" / "skills" / "biz" / "SKILL.md"
    other_skill.parent.mkdir(parents=True, exist_ok=True)
    other_skill.write_text(
        "## Gotchas (Các Điểm Hay Sai Thực Chiến Cần Khóa Chặt — Chuẩn AAIF v4.0)\n",
        encoding="utf-8",
    )

    res = guard.run_guard(workspace=tmp_path, config_path=cfg, paths=[str(other_skill)])
    assert res["status"] == "pass"
    assert res["violations_count"] == 0


def test_staged_diff_only_checks_added_lines(tmp_path: Path) -> None:
    cfg_data = json.loads(REAL_BOUNDARIES.read_text(encoding="utf-8"))
    diff_sample = """diff --git a/.agents/skills/seniordevops/SKILL.md b/.agents/skills/seniordevops/SKILL.md
index 1111111..2222222 100644
--- a/.agents/skills/seniordevops/SKILL.md
+++ b/.agents/skills/seniordevops/SKILL.md
@@ -36 +36,2 @@
-### Tách Vai cũ
+### Tách Vai chuẩn AAIF-BOK
+Bổ sung sai: nhắc cứng 4x20 | 8-5-5 ở dòng mới
"""
    added_map = guard.parse_unified_zero_diff(diff_sample)
    rel = ".agents/skills/seniordevops/SKILL.md"
    assert added_map[rel] == [
        (36, "### Tách Vai chuẩn AAIF-BOK"),
        (37, "Bổ sung sai: nhắc cứng 4x20 | 8-5-5 ở dòng mới"),
    ]
    findings = guard.scan_numbered_lines(rel, added_map[rel], cfg_data)
    assert len(findings) == 1
    assert findings[0]["line"] == 37

    # Dòng cũ không chạm tới hoặc chỉ sửa thành pointer hợp lệ -> PASS
    clean_diff = """diff --git a/.agents/skills/seniordevops/SKILL.md b/.agents/skills/seniordevops/SKILL.md
+++ b/.agents/skills/seniordevops/SKILL.md
@@ -10 +10 @@
+Xem chuẩn [AAIF-BOK](../../../docs/framework/README.md).
"""
    clean_map = guard.parse_unified_zero_diff(clean_diff)
    assert guard.scan_numbered_lines(rel, clean_map[rel], cfg_data) == []
