# Quy trình thiết kế AI Agent chuẩn hóa 6 pha

> **Phạm vi:** Quy trình thống nhất từ lúc khảo sát nhu cầu đến khi đưa vào sử dụng và tháo bỏ bước thừa theo `AAIF-BOK V4.5`, kết hợp phương pháp [`S-I-P-O-C-Im-St-Mo`](SPEC_SIPOC_IMSTMO_METHODOLOGY.md), chiến lược ưu tiên tái sử dụng từ kho có sẵn (Catalog-First Reuse) qua danh mục nhân sự RM và kho công thức `ak-hub`, rồi chốt duyệt kiến trúc trên phần mềm `SKILL OS`.

## Mục lục

1. [1. WHAT Tổng quan luồng thiết kế 6 pha và 3 cổng chặn](#1-what-tổng-quan-luồng-thiết-kế-6-pha-và-3-cổng-chặn)
2. [2. WHY Căn nguyên cần pha lọc Không-AI và ưu tiên tái sử dụng](#2-why-căn-nguyên-cần-pha-lọc-không-ai-và-ưu-tiên-tái-sử-dụng)
3. [3. HOW Triển khai chi tiết sáu pha từ Pha 0 tới Pha 5](#3-how-triển-khai-chi-tiết-sáu-pha-từ-pha-0-tới-pha-5)
4. [4. CHECK Tiêu chí đạt cổng và liên kết tài nguyên](#4-check-tiêu-chí-đạt-cổng-và-liên-kết-tài-nguyên)

---

## 1. WHAT Tổng quan luồng thiết kế 6 pha và 3 cổng chặn

Thay vì mở cửa sổ trò chuyện lên viết câu lệnh ngay khi vừa nhận đề bài, chúng ta chia quá trình xây dựng trợ lý AI thành 6 pha nối tiếp nhau. Mỗi pha có đầu vào, đầu ra, người chịu trách nhiệm và 3 cổng dừng kiểm soát rõ ràng trước khi sản phẩm chạm vào công việc thật.

Tại sao bạn cần 3 cổng chặn này? Nếu thiếu **Cổng 1** sau Pha 0-1, đội ngũ rất dễ xây nhầm trợ lý AI cho một việc chỉ cần công thức bảng tính. Nếu thiếu **Cổng 2** sau Pha 2-4, kỹ sư dễ đóng gói trùng vai hoặc bỏ lọt lỗ hổng ranh giới trên sơ đồ kiến trúc. Cuối cùng, **Cổng 3** ở Pha 5 buộc một người chấm độc lập kiểm chứng bằng bộ đề mù trước khi giao ra dùng thật.

- **Nguyên tắc đặc tả trước khi viết mã:** Mọi trợ lý hay gói kỹ năng mới đều đi qua Cổng 1 (hoàn tất bản khảo sát nhu cầu `JTBD` và bảng bóc tách quy trình `SIPOC`), Cổng 2 (con người duyệt kiến trúc Atom trên phần mềm `SKILL OS`) rồi mới qua Cổng 3 (nghiệm thu độc lập theo kỷ luật `DC2`).
- **Ưu tiên tìm đồ có sẵn trước khi làm mới (Catalog-First Reuse):** Ở Pha 2, bạn rà kho hiện có trong danh mục kỹ năng và trợ lý nội bộ của tổ chức cùng 148 công thức tại `ak_hub_148_mapped_catalog.json` để đấu nối hoặc kế thừa trước khi mở mới.

| Pha | Trọng tâm công việc | Đầu ra chính cần bàn giao | Điểm dừng của con người |
| :--- | :--- | :--- | :--- |
| **Pha 0** | Khảo sát nhu cầu `JTBD` và chạy 5 luật lọc Không-AI (`DC1`, `D1`) | Bản phân tích nhu cầu, điều kiện dừng và hồ sơ quy mô (`PROF-*`) | Con người chốt bài toán thật và quy mô |
| **Pha 1** | Bóc tách quy trình `S-I-P-O-C-Im-St-Mo` và gắn nhãn tin cậy (`D6.1`) | Bảng chặng công việc có cột quyền bỏ qua người duyệt (`Can Skip Human?`) | Tự chạy ở bước an toàn; dừng xin duyệt khi ghi, xóa hoặc chi tiền |
| **Pha 2** | Săn tái sử dụng từ kho nhân sự `RM` và kho công thức `ak-hub` (`L3`) | Phiếu đối chiếu hướng đi: dùng lại, bọc lại hoặc mở mới | Duyệt mở mới nếu chứng minh được kho chưa có |
| **Pha 3** | Lắp ghép khung `4x20 \| 8-5-5`, tuân thủ `G01..G15` và đóng gói plugin | Bộ tệp theo khuôn mẫu chuẩn, hồ sơ cấu hình gói và danh mục kép | Rà ranh giới giữa tư duy nghề và sổ tay công cụ (`G15`) |
| **Pha 4** | Nạp thẳng vào `SKILL OS`, soi 16 luật kiểm tra và đối chiếu nỗi đau | Đồ thị cấu trúc và liên kết ở trạng thái đã duyệt | Duy nhất con người ký duyệt trên giao diện trực quan |
| **Pha 5** | Kiểm thử độc lập `DC2`, bàn giao 3 đầu mối và đặt lịch tháo cùm (`DC4`) | Báo cáo bộ đề 60/40, kiểm thử trên thư mục tạm, sổ `RM` và `ASI` | Chủ cổng `DC2` độc lập với tác giả ký phát hành |

---

## 2. WHY Căn nguyên cần pha lọc Không-AI và ưu tiên tái sử dụng

Làm AI bỏ qua bước sàng lọc thường dẫn tới hai cái giá đắt đỏ. Một là dùng vòng lặp AI tốn gấp 10 đến 20 lần chi phí chỉ để giải bài toán có quy luật cố định vốn làm bằng truy vấn SQL hay mã Python sạch đẹp hơn nhiều. Hai là tạo ra hàng loạt kỹ năng mới giẫm chân lên nhau dù kho nhân sự RM hay 148 công thức tại `ak-hub` đã có sẵn lời giải.

Việc rà kho có sẵn và đẩy công thức ít dùng xuống Kho Lạnh `L3` giúp mặt tiền khởi động của bạn luôn dưới trần 35.000 ký tự. Riêng Hồ sơ Cá nhân (`PROF-SOLO`) giữ dưới 12 công cụ để mô hình không bị rối chọn nhầm. Đồng thời, cổng `SKILL OS` và kỷ luật `DC2` kiểm tra chéo 15 luật chủ quản (`G01..G15`) cùng 16 luật kiểm tra kỹ thuật (`SKL-01..SKL-16`) ngay trên bản vẽ kiến trúc trước khi mở chạy thật.

---

## 3. HOW Triển khai chi tiết sáu pha từ Pha 0 tới Pha 5

### Pha 0 · Khảo sát nhu cầu JTBD và bộ lọc Không-AI

Mục tiêu của Pha 0 là chặn lãng phí ngay từ phút đầu, trước khi chúng ta viết bất kỳ dòng hướng dẫn hay mã nguồn nào.

- **Bước 0.1 Khảo sát thuần không gian vấn đề (JTBD):** Bạn xác định rõ ai là người trực tiếp làm việc này (Job Executor), việc cốt lõi cần hoàn thành, bản đồ các bước làm hiện tại, kết quả mong đợi và 5 cờ đỏ khả thi (`D1C.0`). Cả nhóm không vội bàn công cụ AI khi chưa chạm đúng điểm nghẽn.
- **Bước 0.2 Chạy Bộ lọc 5 luật Không-AI:** Nếu bài toán giải quyết trọn vẹn bằng truy vấn SQL, công thức bảng tính, quy tắc rẽ nhánh cố định, mã cố định không tốn phí AI hay biểu mẫu tĩnh thì dừng ngay việc tạo trợ lý AI (`D1C.1`).
- **Bước 0.3 Đối chứng Cấp 1 (`D1`):** Chọn hạng mô hình vừa tầm bài toán (`D1.1`) rồi chạy thử trên một phiên trò chuyện đơn giản. Bạn dùng 3 đòn bẩy câu lệnh gồm chuẩn đầu ra mong muốn, yêu cầu AI tự phản biện lỗi và gọi đúng tên khung tư duy (`D1.2`, `D1.3`, `ASP-1`). Chỉ chuyển sang đóng gói thành phần mềm khi việc lặp lại đủ nhiều.
- **Bước 0.4 Chốt kinh tế và quy mô:** Dự toán hệ số lặp 10-20x lượt hỏi đơn cộng thêm 30% chi phí nếu phối hợp nhiều trợ lý (`D1C.2`). Sau đó chúng ta chốt điều kiện dừng dự án (Kill Criteria) kèm ngưỡng chất lượng tối thiểu và tài liệu yêu cầu chuẩn (`MVQ/ARD`, `D1C.3`). Tiếp theo là diễn thử thủ công bằng sức người rồi sửa nhanh 3-4 vòng trên 9-12 ca mẫu (Wizard-of-Oz/RITE, `D1C.4`) trước khi khóa một trong ba Hồ sơ Quy mô (`PROF-SOLO`, `PROF-TEAM`, `PROF-ENT`).

### Pha 1 · Bóc tách S-I-P-O-C-Im-St-Mo và phân vai thực thi

Khi bài toán vượt qua Pha 0, bạn chia quy trình thành từng chặng nhỏ độc lập theo chuẩn [`SPEC_SIPOC_IMSTMO_METHODOLOGY.md`](SPEC_SIPOC_IMSTMO_METHODOLOGY.md) và mẫu `SIPOC_IMSTMO_BLUEPRINT_TEMPLATE.md`.

- **Bước 1.1 Chọn độ chi tiết phù hợp:** Dùng mẫu 3 trục khi thăm dò nhanh. Dùng mẫu giản lược (Compact) cho kỹ năng đơn lẻ chạy thật, tách rõ nguồn vào, xử lý, đầu ra, quyền bỏ qua người duyệt và khóa chỉ mục. Dùng mẫu đầy đủ 8 trục (Full) kèm phương án xử lý khi gặp lỗi cho hệ nhiều chặng hoặc rủi ro cao.
- **Bước 1.2 Phân tầng tin cậy đầu vào (`SIPOC-SI`):** Ghi rõ nguồn dữ liệu đến từ người dùng, tệp nội bộ hay trang web bên ngoài. Gắn nhãn Tin cậy (Trusted) hoặc Chưa tin cậy (Untrusted) để nối thẳng vào tường lửa ngữ cảnh `D6.1` và chặn đọc quá 32 KB mỗi lượt.
- **Bước 1.3 Phân vai Code, AI và Con người:** Trên trục xử lý (`SIPOC-P`), chúng ta đẩy hết phần tính toán, lọc dữ liệu và kiểm định định dạng xuống mã cố định không tốn phí AI. Phần đọc hiểu ngôn ngữ mới dành cho mô hình AI. Cột quyền bỏ qua người duyệt (`Can Skip Human?`) bắt buộc chọn dứt khoát Có, Không hoặc Tạm dừng khi chạm điều kiện rủi ro (`Conditional-HOTL`), nghiêm cấm bỏ trống theo luật `SKL-09`. Ở mức tạm dừng theo điều kiện, trợ lý tự chạy ở bước an toàn nhưng dừng xin phép người khi ghi đè, xóa dữ liệu hay chi tiền.
- **Bước 1.4 Tách kết quả ngay lập tức khỏi tác động dài hạn:** Định danh chuẩn dữ liệu đầu ra (`SIPOC-O`) ngay lúc xong chặng. Chốt sẵn bộ tiêu chuẩn chấm độc lập (`SIPOC-ST`, tách 60/40) trước khi chạy, định nghĩa tác động nghiệp vụ đo sau này (`SIPOC-IM`) và gắn nơi lưu vết cố định (`SIPOC-MO`).

### Pha 2 · Săn tái sử dụng danh mục RM và ak-hub trước khi chế tác

Pha 2 giúp chúng ta ngăn tình trạng làm lại bánh xe bằng nguyên tắc ưu tiên tìm đồ có sẵn trong hai kho tài sản sống của hệ thống.

- **Bước 2.1 Rà lực lượng và kỹ năng sẵn có trong kho nội bộ của tổ chức:** Mở danh mục trợ lý và kỹ năng tái sử dụng của đội ngũ (phân loại theo nghiệp vụ như Nội dung, Viết bài, Học liệu, Vận hành) để chọn thành phần kế thừa khớp với bảng bóc tách ở Pha 1.
- **Bước 2.2 Rà 148 công thức mở rộng ở kho `ak-hub`:** Mở `ak_hub_148_mapped_catalog.json` đã gắn sẵn nhóm miền, chặng quy trình (`SIPOC-SI..MO`) và các khối `8-5-5` cho toàn bộ 148 công thức `ak-*` nằm ở Kho Lạnh `L3`.
- **Bước 2.3 Ra quyết định theo 3 hướng (Reuse / Wrap / Build New):** Nếu có sẵn trợ lý hay kỹ năng khớp từ 80% trở lên, ủy quyền dùng lại thay vì viết mới. Nếu có sẵn phần mềm hay công thức `ak-*` ở Kho Lạnh `L3`, đọc tham khảo hoặc bọc lại theo chuẩn App-Wrapper. Chúng ta chỉ tạo gói mới khi chứng minh được khoảng trống thực sự không trùng vai.

### Pha 3 · Lắp ghép khối 4x20 và 8-5-5 kèm đóng gói plugin

Tại Pha 3, bản thiết kế của bạn thành hình từ đúng bộ khuôn mẫu tại `04_Templates_And_Catalogs/INDEX.md`.

- **Bước 3.1 Chọn đúng khuôn theo Tam phân lập:** Tùy mức độ tự chủ của gói mới, chúng ta chọn một trong bốn khuôn mẫu chuẩn sau:
  - Với kỹ năng đơn lẻ (`ASP-2`, `ASP-3`), bạn dùng mẫu gói kỹ năng chuẩn (Skill Package).
  - Với dây chuyền chia chặng theo thứ tự không vòng lặp (`Workflow DAG`, `ASP-5`, `D5.1`), bạn dùng mẫu dây chuyền tất định để mã nguồn giữ nhịp từ đầu tới cuối.
  - Với tác nhân tự chủ (`ASP-6..7B`), chúng ta dùng gói Hai Hợp Đồng gồm đủ 6 tệp (`SKILL.md`, `JD.md`, `Memory.md`, `ToDo.md`, `handoff.md`, `skillos_plugin.json`).
  - Nếu bọc phần mềm có sẵn bên ngoài, bạn dùng mẫu kiến trúc bọc ứng dụng (`App-Wrapper`, `D3.1..D4.4`, `G15`).
- **Bước 3.2 Giữ nghiêm 15 Luật Đơn Chủ Sở Hữu (`G01..G15`):** Bạn rà soát để tách phần tư duy nghề (`D3.2`) khỏi sổ tay công cụ (`D4.1`) theo luật `G15`. Đoạn mô tả nhận diện kỹ năng (`D3.1`) giữ tối đa 180 ký tự (`G14`). Đồng thời, bạn tách chữ ký băm an toàn khỏi thẻ bấm duyệt (`G12`) và giữ dưới 12 công cụ nếu thuộc Hồ sơ Cá nhân (`PROF-SOLO`).
- **Bước 3.3 Khai báo hồ sơ cấu hình gói và danh mục kép:** Bạn xuất tệp hồ sơ khai báo cấu hình gói (`manifest`, tệp `skillos_plugin.json`). Tệp này ghi rõ loại gói, hồ sơ quy mô, từng bước bóc tách kèm trạng thái người duyệt và danh sách mã kiến trúc. Với hệ nhóm lớn hoặc doanh nghiệp, hãy đính kèm danh mục kép (`Dual BOM`) liệt kê đồng thời thành phần phần mềm lẫn phiên bản mô hình AI đi kèm trước khi nạp vào `SKILL OS`.

### Pha 4 · Nạp SKILL OS và con người duyệt kiến trúc

Pha 4 đưa gói vừa đóng vào phần mềm quản trị kiến trúc `SKILL OS` để kiểm tra kỹ thuật trước khi cho chạy thử.

- **Bước 4.1 Nạp trực tiếp không nhân bản (Zero-Clone) và kiểm tra 16 luật:** Chạy lệnh `skillos plugin import` (hoặc `skillos sync --apply` khi cập nhật gói cũ) để đọc thẳng cấu trúc từ bản gốc thay vì sao chép nhiều bản. Tiếp theo, chạy `skillos lint --strict` để soi đủ 16 luật `SKL-01..SKL-16` cho tới khi không còn lỗi Đỏ nào.
- **Bước 4.2 Chẩn đoán độ phủ Nỗi đau và Khoảng trống:** Chạy `skillos diagnose` để đối chiếu gói mới với 27 nỗi đau `PP-01..PP-27` và 10 khoảng trống thực địa `GAP-01..GAP-10` khớp với Hồ sơ Quy mô.
- **Bước 4.3 Con người kiểm tra trên giao diện trực quan:** Bạn mở `skillos ui` (`http://127.0.0.1:8790`) để rà từng khối Atom và liên kết đang ở trạng thái nháp AI. Người phụ trách để lại ghi chú nếu thấy lệch ranh giới hoặc bấm ký duyệt chính thức bằng tài khoản người thật. Mọi tài khoản AI mang tiền tố `@` đều bị lõi hệ thống chặn ký duyệt theo luật `SKL-05`.

### Pha 5 · Kiểm định độc lập DC2, bàn giao và tháo cùm định kỳ

Pha cuối cùng giúp bạn bảo đảm chất lượng đầu ra khách quan và giữ hệ thống không bị nặng nề theo thời gian.

- **Bước 5.1 Kiểm định bằng mã cố định và thư mục tạm cô lập (`tmp_path`):** Chạy bộ kiểm định bằng mã cố định không tốn phí AI kèm rà chống học vẹt (`python skills/skill/scripts/lint_skill_package.py --strict-v5 --audit-overfit`). Sau đó chạy `pytest -p no:asyncio` trên bản sao dữ liệu đặt trong thư mục tạm cô lập (`tmp_path`) để kiểm tra hành vi thật mà không dùng kết quả giả lập. Kiểm tra lại bộ đề đánh giá `evals/` theo tỷ lệ 60/40 (`D2C.4`).
- **Bước 5.2 Thẩm định mù đa chiều bởi chủ cổng `DC2`:** Chạy quy trình kiểm tra tại cổng thẩm định Audit và đối chiếu rò rỉ trí nhớ (`python skills/audit/scripts/run_audit.py`). Người đứng tên tác giả không được phép tự ký duyệt sản phẩm do mình làm ra (`G07`, `G09`).
- **Bước 5.3 Bàn giao 3 đầu mối và đặt lịch tháo bước thừa theo quý:** Cập nhật chỉ mục nhân sự và kỹ năng vào kho nhân sự RM, ghi nhật ký bàn giao vào hệ thống quản lý Sprint ASI và báo qua luồng trợ lý điều hành SEC nếu chạm việc điều phối lãnh đạo. Cuối cùng, chúng ta đặt lịch `DC4.2` rà soát đối chứng A/B theo quý để cắt bỏ các bước giàn giáo thừa trong khi vẫn bảo toàn 3 Rào Bất biến.

---

## 4. CHECK Tiêu chí đạt cổng và liên kết tài nguyên

1. **Cổng 1 (sau Pha 0-1):** Bản phân tích nhu cầu `JTBD` vượt qua kiểm định ở `~/.gemini/config/skills/jtbd/scripts/validate_jtbd.py --strict-no-solutions` với 0 lỗi, đi kèm bảng `SIPOC` khai báo đầy đủ cột `Can Skip Human?`.
2. **Cổng 2 (sau Pha 2-4):** Phiếu đối chiếu kho nhân sự RM và kho công thức `ak-hub` đầy đủ, lệnh `skillos lint --strict` đạt 0 lỗi Đỏ và con người đã ký duyệt chính thức trên `SKILL OS`.
3. **Cổng 3 (sau Pha 5):** Kiểm thử trên thư mục tạm cô lập vượt qua toàn bộ ca kiểm bắt buộc không còn lỗi, bộ đề 60/40 giữ độ ổn định `pass^3` và biên bản nghiệm thu `DC2` được ký bởi người độc lập với tác giả.
