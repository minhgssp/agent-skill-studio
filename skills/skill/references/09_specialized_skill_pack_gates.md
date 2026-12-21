# Cổng Chuyên Biệt Khi Đóng Gói Style Video, Daemon Chạy Nền & Agent Tự Chủ Cronjob (`09_specialized_skill_pack_gates.md`)

- **Chỉ kích hoạt khi:** Tổ 5 (`skill` `skill`) đóng gói hoặc kiểm toán kỹ năng/nhân sự thuộc đúng 3 nhóm đặc thù: (1) Style Video `*-stage-designer` / cắt giấy GenAI, (2) Skill có tiến trình Daemon chạy nền trên Windows, hoặc (3) **Agent có tính tự chủ cao, chạy cronjob định kỳ (`SUB07`)**.
- **Không áp dụng cho:** Các Skill tĩnh thông thường chạy 1 lần theo lệnh (không render video sân khấu, không chạy Daemon nền và không chạy cronjob tự chủ như kỹ năng viết ngắn, tra cứu nhanh).

---

## 1. Cổng Đóng Gói Style Video & Sprite Cắt Giấy (`video-studio`)
- **Chỉ kích hoạt khi** tạo hoặc nâng cấp `*-stage-designer` hoặc sprite GenAI.
- Đăng ký đủ 8 Trụ cột + Positive/Negative Triggers vào `video_style_registry.json`, đồng bộ qua `sync_stage_skills.py`, và chạy `verify_video_style_compliance.py` đạt `APPROVED (7/7 Gates · 100/100)`.
- Nếu sinh sprite cắt giấy bằng GenAI: bắt buộc chạy thực nghiệm đối chứng `A/B/C Test`, dùng quy trình 2 bước (`Natural-First -> Reference-to-Chroma-Key V2`) và cổng chống chữ đè nhân vật `0.0 px²`.

## 2. Cổng Chống Chữa Cháy & 3 Bằng Chứng Vật Lý Cho Daemon
- **Chỉ kích hoạt khi** Skill chứa tiến trình nền (`Daemon` / `Watcher` / `Recorder`) hoặc đồng bộ đa máy.
- Cấm chữa cháy bằng lệnh tay rồi bỏ mặc script gốc; sửa tại SSOT và chạy `node_commander_cli.py version-audit --fix` đồng bộ 100% SHA-256.
- Mọi Daemon Windows phải thoát Job Object bằng **WMI `Win32_Process.Create`** và xác minh 3 bằng chứng vật lý (PID sống sau khi lệnh cha thoát + nhịp tim `updated_at` tươi mới + tệp đầu ra tăng byte thực tế).

## 3. Cổng Tự Chủ & Tự Phục Hồi Cho Agent Chạy Cronjob Định Kỳ (`Autonomous Cron Self-Healing Gate`)
- **Phạm vi kích hoạt:** Bắt buộc áp dụng khi `CREATE` hoặc `UPGRADE` các Agent có tính tự chủ cao, vận hành bằng cronjob / nhịp sinh học định kỳ (`SUB07`).
- **Chu trình 5 bước bắt buộc cấy vào quy tắc vận hành của Agent (`SKILL.md` + `JD.md` + SOP):**
  1. **Chạy cronjob định kỳ:** Tự động đánh giá tình hình, kiểm tra tiến độ, rà soát lại mục tiêu và nhiệm vụ.
  2. **Gặp lỗi ưu tiên điều tra & đánh giá rủi ro bằng `/audit`:** Khi phát hiện sự cố hoặc điểm nghẽn, ưu tiên điều tra nguyên nhân gốc và gọi `/audit` để phân tầng rủi ro (`LOW` / `MEDIUM` / `HIGH`).
  3. **Lên `/plan` fix & Thẩm định lại bằng `/audit`:** Khi đã biết lý do, lập `/plan` sửa lỗi rồi gọi `/audit` thẩm định lại plan và vá toàn bộ lỗ hổng của plan trước khi chạm vào hệ thống.
  4. **Không có rủi ro lớn -> Triển khai bằng `implement` & Ghi lịch sử vào văn phòng riêng:** Nếu xác nhận không có rủi ro lớn, triển khai bản sửa bằng `implement`, chạy kiểm thử xác nhận, và **ghi chép đầy đủ lịch sử sự cố cùng kết quả xử lý vào văn phòng riêng của Agent phụ trách** (`offices/<Văn_phòng_Agent>/`).
  5. **Có rủi ro lớn -> Dừng an toàn & Gọi `messaging-notifier`:** Tuyệt đối không tự ý vượt rào; giữ trạng thái an toàn và gọi `messaging-notifier` gửi tin nhắn nhờ CEO hỗ trợ.
- **Tiêu chí nghiệm thu khi `/skill` chạy `AUDIT` / `UPGRADE`:** Xác minh `SKILL.md` (`<operating_rules>`), `JD.md` (`SUB05`, `SUB07`) và SOP của Agent tự chủ thể hiện đủ 5 bước trên, bao gồm cơ chế ghi nhận lịch sử tại văn phòng riêng của Agent phụ trách.
