# Khung Phản Tư 7 Lớp, 7 Cấp Nâng Cấp Lắp Ghép (`1..7B`) & Bảo Trì Định Kỳ (`01_seven_layer_reflection_framework.md`)

> **Mục đích:** Cẩm nang tự phản tư, săn bẫy tư duy và bảo trì định kỳ (`--mode maintain`) khi thiết kế mới, nâng cấp hoặc kiểm toán Skill, Workflow và AI Agent (cả lập trình lẫn phi lập trình). Khung 7 Cấp Nâng Cấp Phi Tuyến Tính (`1..7B`) + 3 Nhóm Hành động Vận hành và Ma trận Phân công `5` Cấp nằm tập trung tại [`../../../references/01_seven_tier_architecture_and_taxonomy.md`](../../../references/01_seven_tier_architecture_and_taxonomy.md) và [`../../../references/11_deterministic_cli_invariants_and_runtime_telemetry.md`](../../../references/11_deterministic_cli_invariants_and_runtime_telemetry.md) để bảo đảm một nguồn chân lý duy nhất.

---

## 1. Nguyên Lý Xương Sống Tất Định & Phản Tư Theo 7 Cấp Nâng Cấp (`1..7B`)

1. **Hạ tầng xung quanh AI quyết định độ bền:** Cấu trúc kho dữ liệu sạch, CLI chuẩn, bộ kiểm thử tự động, bất biến khóa bằng mã và vòng phản hồi nhanh giúp kết quả ổn định xuyên suốt dù thay mô hình AI. Với các tác vụ phi lập trình, `70–80%` thao tác xung quanh (nhập xuất sổ sách, kiểm tra điều kiện, chống trùng, hoàn lại, ghi nhật ký) đều khóa được bằng CLI `0`-token.
2. **Câu hỏi tự phản tư dọc theo 7 Cấp nâng cấp phi tuyến tính (`1..7B`) & 3 Nhóm Vận hành:**
   - *Cấp 1 & Cấp 2 (Chống đóng gói thừa — Chọn Model/Lệnh gốc & Bối cảnh nền):* Ở **Cấp 1**, đã thử chọn đúng Model và tối ưu câu lệnh gốc / từ khóa tư duy (*Steelman, Pre-mortem, First Principles...*) chưa, hay đẻ ra một gói Skill thừa? Ở **Cấp 2**, đã tận dụng quy tắc thư mục/`Index.md`/`README.md` và tách rạch ròi `Memory.md` (`3` ngăn dự án) khỏi `## Gotchas` (`5–7` bẫy riêng kỹ năng) chưa?
   - *Cấp 3 (Chuẩn kỹ năng thuần lời nói, chế độ kích hoạt & quản trị danh mục):* Mô tả S.T.N. đã hợp lệ `PyYAML`, tách bạch đủ vế dương lẫn vế âm, bỏ `when_to_use`/mã nội bộ/tự lặp tên lệnh, và phân đúng `1/3` chế độ kích hoạt (tự nạp hay gọi tay/chờ duyệt hay chuyển quy tắc thư mục `AGENTS.md`) chưa? Kỹ năng này có nên giữ ở mặt tiền Tầng 1 không hay rút vào `subskills/`, ranh giới loại trừ có đối xứng hai chiều với láng giềng và vượt bài kiểm chứng `60/40` sát biên + đối chứng Chatbot thuần túy chưa? Đã tách tệp `> 30` dòng sang `references/` và bảng tĩnh sang `assets/` chưa? Có dùng Regex cứng thay AI chấm ngữ nghĩa, hoặc gộp `>= 4` tiêu chí mềm vào `1` phiên không?
   - *Cấp 4 (Công cụ, Data Locality & 13 loại đồ nghề):* Đã giữ dữ liệu tại máy đi qua `scripts/`/`Stdio` tách khỏi `Streamable HTTP`, tắt bớt nhóm công năng thừa, chọn đúng trong **13 loại đồ nghề kỹ thuật** và phân biệt `Plugin` vs `Connector` chưa? Đã khóa đủ **Hàng rào 3 lớp** (`Settings`/`Hooks` Xanh–Vàng–Đỏ $\to$ thư mục đệm $\to$ CLI hoàn lại + nhật ký) và **cấm lỗi im lặng** chưa?
   - *Cấp 5 vs Cấp 6 (Hai lựa chọn song song & vạch trần "Agent giả danh"):* Đây là dây chuyền bước cố định (`--type workflow` Cấp 5 có bảng trung gian cột cứng `--stage 1/2`) hay nhân sự AI tự chủ Cấp 6 (có thể bật thẳng không cần Cấp 5, dùng `/plan` + tiêu chí quan sát trên đĩa, cầu chì đổi hướng `3` lượt + `/goal`, kiểm chứng độc lập, Văn phòng Sống `5` tệp, `/compact` + `handoff.md`)?
   - *Cấp 7 (Bộ lọc 3 Ngưỡng, Nhánh 7A vs 7B & `6` khóa điều phối):* Có thực sự chạm ít nhất `1/3` ngưỡng trước khi chia nhiều AI không? Đã khóa chuyển giao đường dẫn `@` + JSON cứng + trần `30` dòng, `Bang_Trang_Thai_Chung.md` khóa quyền ghi theo từng dòng, phòng sạch hậu kiểm trích dẫn, phễu lọc sớm + ngắt ngang đồng loạt, luật dừng `2–3` vòng + `Người chốt cuối`, và cách ly vùng làm việc độc quyền gộp cuối chưa?

---

## 2. 7 Lăng Kính Phản Tư Thực Thi & 7 Lỗi Tư Duy Cần Tránh

Khi soi một Skill, Workflow hoặc AI Agent cụ thể, đối chiếu cả `7` lăng kính sau để vạch trần dấu hiệu "giả an toàn":

1. **Hình dáng kho & Dọn rác (*Ảo giác vỏ sạch*):** `SKILL.md` rất gọn nhưng `references/` đầy tệp thừa không ai đọc hoặc lệnh mẫu trong tài liệu bị sai đường dẫn, khiến AI mới mở lên bị nhiễu hoặc hiểu nhầm.
2. **Phân tích tĩnh tầng thực thi (*Bỏ sót kiểm tra cơ học*):** Lỗi đường dẫn, lỗi cú pháp, lệnh tương tác `input()`, vượt ngưỡng `8 KB` rule hay lỗi `--json` hoàn toàn bắt được trong `1` giây bằng linter/AST nhưng lại để AI chạy thử mới lộ.
3. **Kiểm thử độc lập & Sa bàn (*Tự đá bóng tự thổi còi*):** Không dựng thư mục giả lập `tmp_path` chạy trong vài giây; hoặc tự sửa xong tự đọc bằng mắt rồi tuyên bố đạt chuẩn mà không qua kiểm thử và kiểm định mù độc lập.
4. **Bất biến khóa cứng bằng code (*Nhầm lời dặn với bất biến*):** Mọi quy tắc sống còn ("không xóa cứng", "không ghi đè", "không gửi nhầm kênh") chỉ viết bằng văn xuôi trong `JD.md` mà code CLI không hề kiểm tra hoặc không hoàn lại được.
5. **Quan sát vận hành thực tế (*Mù sau xuất xưởng*):** Không đọc `reports/cli_telemetry.jsonl` để biết lệnh nào lỗi nhiều nhất ngoài đời thật; hoặc trộn log quét hàng loạt làm sai lệch tỷ lệ lỗi của riêng kỹ năng.
6. **Vòng phản hồi nhanh & Ba thái cực phân công sai:** Lười đóng gói (để AI tự chế lệnh shell lặp lại mỗi phiên), cứng nhắc máy móc (dùng từ khóa cứng chấm câu chữ), hoặc nhồi quá `>= 4` tiêu chí LLM vào `1` phiên gây mỏi mắt và ảo giác.
7. **Đánh giá kích hoạt học vẹt & Khả chuyển giả:** Chỉ test câu lệnh chứa sẵn tên kỹ năng thay vì tình huống tự nhiên và bẫy gần nghĩa; hoặc rò mã đề benchmark (`OVERFIT_BENCHMARK_LEAK`) / vá regex chữ ghép 1 lần (`OVERFIT_REGEX_ADVISORY`) vào gói kỹ năng sản xuất; hoặc dùng tính năng riêng của Antigravity nhưng không gắn nhãn `[Antigravity Native]`.

---

## 3. Hướng Tư Duy Khi Tạo Mới vs Kiểm Toán Lại

- **Khi thiết kế mới (`CREATE`):** Khóa Cổng Chẩn Đoán 7 Cấp Nâng Cấp Phi Tuyến Tính (`1..7B`) trước $\to$ tách phần lặp/an toàn xuống CLI (`--help`, `--json`, `--dry-run`, `manifest`, mã thoát chuẩn + chỉ dẫn tự sửa) $\to$ dựng kiểm thử `tmp_path` $\to$ mới viết `SKILL.md` tinh gọn kèm `## Gotchas`.
- **Khi kiểm toán & nâng cấp (`AUDIT` / `UPGRADE`):** Đọc song song `SKILL.md`, `JD.md`, `scripts/`, `tests/` và nhật ký vận hành `cli_telemetry.jsonl`. Kiểm tra `3` câu: *(1) Lệnh mẫu có chạy thật được từ gốc workspace không? (2) Lỗi hay gặp trong nhật ký đã biến thành bất biến code hay `## Gotchas` chưa? (3) Có thao tác lặp nào AI vẫn đang phải tự xoay xở đáng lẽ thuộc về CLI không?*
- **Khi bảo trì định kỳ (`--mode maintain`):** Thực hiện `4` việc độc lập với pha tạo mới:
  1. **Vệ sinh ngữ cảnh 3 bên:** Chạy `/compact`, thay thế trực tiếp quy tắc mâu thuẫn trong `AGENTS.md` (giữ `<= 8 KB`), và giữ `Memory.md <= 150` dòng + `ToDo.md` sạch `[x]`.
  2. **Kiểm toán & Cắt tỉa Overfitting định kỳ (`--audit-overfit`):** Chạy `lint_skill_package.py --audit-overfit --all-skills .agents/skills --strict-v5 --json`; xóa 100% mã đề bài test/bảng điểm cũ rò vào quy chuẩn, tách cứng nhánh tự cải tiến (`D8`) khỏi bộ đề ẩn ngoài mẫu (`DC2`), và rút gọn các regex/luật vá 1 lần thành nguyên lý tổng quát (`<= 2` đợt cắt tỉa/chu kỳ).
  3. **Rà 5 bẫy tự chủ trước `/plan`:** Kiểm tra trước khi giao việc dài: (i) dùng ngữ cảnh cũ, (ii) chốt không qua kiểm chứng tươi mới, (iii) lặp sửa không đổi giả thuyết quá 3 lượt, (iv) sót yêu cầu ban đầu, (v) chạm thao tác mức Đỏ thiếu cổng duyệt.
  4. **Rút bài học 2 luồng nối `cli_telemetry.jsonl`:** Lỗi cá biệt vá ngay tại chỗ; lỗi hệ thống lặp lại hoặc `error_code` tăng đột biến trong telemetry phải lập đề xuất `PROP-*` trình duyệt trước khi sửa quy trình chung.
