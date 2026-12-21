# Đặc tả Kiến trúc Tổng thể V4.5 cho Hệ khung Kỹ thuật Tác nhân AI `4x20 | 8-5-5`

> **Tên chuẩn quốc tế (EN):** **The `4x20 | 8-5-5` Agentic AI Engineering Framework** *(Mã ngắn: `AAIF 4x20 | 8-5-5`)*  
> **Tên chuẩn tiếng Việt:** **Hệ khung Kỹ thuật Tác nhân AI `4x20 | 8-5-5`** · **Hệ Lý thuyết:** **Agentic AI Engineering Body of Knowledge (`AAIF-BOK v4.5`)**  
> **Trạng thái:** Bản đặc tả kiến trúc SSOT `V4.5` tại `docs/framework/` - đã nâng cấp Tầng Triết lý lên **4 Nhóm Nguyên lý – 20 Lời khuyên cụ thể (`3 – 3 – 8 – 6`, Nhóm 3 = `"Tự chủ và Ràng buộc"`)**, kiểm chứng hình thức Z3 SMT & Pure Lean 4, và đối chiếu vi mô 6 nhánh với 4 bài viết Anthropic cùng kho sách O'Reilly chuyên sâu.  
> **Phạm vi:** Tài liệu Hiến pháp SSOT của dự án [`docs/framework/`](README.md) (`PRJ-AAIF-OS`), ánh xạ trực tiếp sang `SKILL OS` (`ontology_seed.json`) và bộ học liệu `06_Web_Portal/`.

## 1. WHAT Mục tiêu và Khung Tổng thể 4x20 và 8-5-5

Hệ khung được khóa ở cấu trúc **4 Nhóm Nguyên lý – 20 Lời khuyên cụ thể (`3 – 3 – 8 – 6`)** làm triết lý nền tảng, điều khiển **8 Khía cạnh Xây dựng Kỹ thuật (`D1..D8`)** kết hợp **5 Kỷ luật Hành động Con người (`DC1..DC5`)** ở Khóa 1 Cá nhân và **5 Trụ cột Hệ điều hành Doanh nghiệp (`P1..P5`)** ở Khóa 2 Doanh nghiệp.

- **Tên gọi chuẩn:** **The `4x20 | 8-5-5` Agentic AI Engineering Framework** (`AAIF 4x20 | 8-5-5` / **Hệ khung Kỹ thuật Tác nhân AI `4x20 | 8-5-5`**) gồm Tầng Triết lý `4x20 Guidelines` (với **Nhóm 3 · Tự chủ và Ràng buộc**), Tầng Khóa 1 `8 Dimensions + 5 Disciplines`, và Tầng Khóa 2 `5 Pillars`, đồng bộ hệ lý thuyết `AAIF-BOK v4.5` và nền tảng phần mềm `SKILL OS` (chiếu trực giao với cây `f0..f6` của `02_giai_phap_he_skill_student.html`).
- **Nguyên tắc phân tách gốc:** Phân biệt rạch ròi giữa thành phần hệ thống cài đặt hoặc tiêm vào tác nhân (`Dimensions`), nghi thức hành động và phán quyết do con người thực hiện (`Disciplines`), và năng lực nền tảng tổ chức vận hành quy mô lớn (`Pillars`).
- **Tách cổng đánh giá độc lập:** Nhánh thu thập dấu vết và tự cải tiến (`D8`) chỉ được phép đề xuất thay đổi; mọi quyền mở cổng phát hành và bảo vệ tập kiểm thử khóa cứng bắt buộc thuộc về Kỷ luật Kiểm thử Độc lập (`DC2`) theo cơ chế chống tự chấm bài.
- **Đường nhựa nền tảng về P4:** Toàn bộ khuôn mẫu khởi tạo nhanh `Golden Paths` hay `Paved Road` và `Centralized MCP/Skill Registry` thuộc Trụ cột Phát hành và Vận hành Ngày 2 (`P4`), tách khỏi Trải nghiệm Người dùng Cuối và Phê duyệt (`P1`) để giữ sự độc lập giữa người vận hành nghiệp vụ và kỹ sư nền tảng.

```mermaid
flowchart TD
    PR["Tầng Triết lý 4 Nhóm x 20 Lời khuyên"] --> C1["Khóa 1 Cá nhân 8 Dimensions + 5 Disciplines"]
    C1 --> D["8 Dimensions Kỹ thuật AI"]
    C1 --> DC["5 Disciplines Hành động Con người"]
    D --> D1["D1 Chọn Model & Lệnh gốc"]
    D --> D8["D8 Quan sát Lõi & Tự tiến hóa"]
    DC --> DC2["DC2 Kiểm thử & Cổng Eval Độc lập"]
    D8 -. "Chỉ đề xuất, cấm chạm tập test khóa" .-> DC2
    C1 --> C2["Khóa 2 Doanh nghiệp 5 Pillars AI OS"]
    C2 --> P1["P1 Trải nghiệm Con người & Trạm Duyệt"]
    C2 --> P2["P2 Dữ liệu, Knowledge Graph & Replay"]
    C2 --> P3["P3 Hạ tầng, Định tuyến & FinOps"]
    C2 --> P4["P4 Đường nhựa Paved Road, Registry, CI/CD & EvalOps"]
    C2 --> P5["P5 Định danh SPIFFE, Pháp lý & Tổ chức"]
```

## 2. WHY Bằng chứng Hình thức và Giải quyết Nợ Kiến trúc V3

Kiểm định trước đó ở V3 bộc lộ lỗ hổng chứng minh tầm thường ở Lean 4, gộp cặp nguyên lý ở P6 và P9, cùng thiếu bảng đối chiếu toàn phần trên toàn bộ 84 đường dẫn bài viết thực tế.

- **Khắc phục chứng minh Lean 4 V4.4:** Thay cấu trúc giả định tĩnh bằng máy trạng thái quy nạp thực gồm trạng thái `Idle`, `Proposed`, `Evaluated`, `Deployed` và định lý `reachable_preserves_eval_gate` chứng minh mọi bản phát hành đều phải đi qua chữ ký của `DC2_EvalOwner` khác tác giả đề xuất.
- **Chứng minh Z3 cho độ đồng nhất 4x20:** Kiểm chứng toàn bộ 20 lời khuyên (`3 - 3 - 8 - 6`) phân bổ về đúng 4 nhóm không rỗng (`Ax1` Chọn đúng việc cho AI, `Ax2` Xây kiến trúc Gọn và Bền, `Ax3` Tự chủ và Ràng buộc, `Ax4` Nâng cấp và Huấn luyện), không trùng ID `P01..P20` và nối khép kín xuống `8-5-5`.
- **Chứng minh tính cần thiết của 8 Dimensions:** Bộ giải Z3 xác nhận 7 chiều bị `UNSAT` khi buộc tách rạch ròi Chọn Model và Lệnh gốc (`ModelSelectionPrompting`), Bảo mật (`SecurityEnforcement`) khỏi Giao diện Người dùng (`HumanInteraction`), trong khi 8 chiều đạt `SAT` với điều kiện `D8` không tự cấp quyền phát hành.
- **Phân hoạch 1 phần 1 trên 84 bài viết thực tế:** Sau khi xử lý xong xung đột ranh giới `D5.5` với `D6.6` bằng cách chuyển `an-toan-luat-dung-vong-tron` về `D5` và tách riêng `D1` Chọn Model & Tối ưu Lệnh gốc (`khoi-diem-chatbot`, `khoi-diem-phu-luc-tu-khoa`), Z3 đối chiếu trực tiếp `ARTICLES` trong `build_site.py` xác nhận 84/84 đường dẫn ánh xạ duy nhất vào một ngăn hợp lệ (`D1 = 2`, `D5 = 14`, `D6 = 6`, `Benchmark = 3`), 0 bài mồ côi, 0 bài `kiem-dinh-*` lọt vào `D8`, và 0 bài `bao-tri-*` lọt vào `D1..D8`.

## 3. HOW Bảng Phân rã Xương cá Đầy đủ 4 Cấp

### 3.1 Tầng Triết lý 4 Nhóm Nguyên lý – 20 Lời Khuyên Cụ Thể (`3 – 3 – 8 – 6`)

> **Tính chất:** Đây là `4` nhóm nguyên lý định hướng tùy chọn (*optional guidelines* — xem bản văn đầy đủ tại [`06_PRINCIPLES_4_GROUPS_20_GUIDELINES_FINAL.md`](06_PRINCIPLES_4_GROUPS_20_GUIDELINES_FINAL.md)), mỗi nhóm neo vào một câu hỏi bao trùm và ánh xạ xuống hệ cấu trúc `8-5-5`.

| Nhóm | Mã | Lời khuyên cụ thể | Cốt lõi triết lý | Hiện thực hóa chính trong `8-5-5` |
| :--- | :--- | :--- | :--- | :--- |
| `Ax1` Chọn đúng việc cho AI (*Việc này có nên giao cho AI không?*) | `P01` | Màng lọc hiệu quả kinh tế | AI tốn chi phí thiết kế, xây dựng, đào tạo và duy trì, nên không phải việc nào giao cho AI cũng có lời | `DC1.2` Ma trận giá trị, `P3.4` AI FinOps, `D1.1` |
| `Ax1` Chọn đúng việc cho AI | `P02` | Màng lọc năng lực và phân vai | Không phải việc nào AI cũng làm tốt; cần phân vai trò phù hợp cho phần mềm, mã truyền thống hoặc con người | `D1C.1` Bộ lọc Không-AI, `D5.1` Luồng tất định, `D1.1` |
| `Ax1` Chọn đúng việc cho AI | `P03` | Màng lọc mức độ tường minh của nghiệp vụ | Việc gì chính con người còn chưa biết cách làm thì AI cũng khó có thể làm được | `D1C.0` Khám phá thực địa, `D1C.3` MVQ/ARD, `D5C.1` Think-Aloud |
| `Ax2` Xây kiến trúc Gọn và Bền (*Xây dựng AI sao cho nhẹ mà dùng được lâu, dễ bảo trì và nâng cấp?*) | `P04` | Tách khối độc lập | Chia nhỏ hệ thống thành các khối cấu trúc độc lập để dễ nâng cấp khi một thành phần thay đổi (nghiệp vụ, đầu ra, mô hình...) | `D3.3`, `P2.1`, `P3.1`, `P4.2` |
| `Ax2` Xây kiến trúc Gọn và Bền | `P05` | Nạp vừa đủ (Lean) | Chỉ nạp vừa đủ những gì AI cần để hoàn thành công việc (vừa đủ ngữ cảnh, vừa đủ khối chức năng), không thừa không thiếu; nếu AI đã làm tốt và ổn định thì không lắp thêm thành phần mới | `D2.1`, `D2.2`, `D3.1`, `D4.2` |
| `Ax2` Xây kiến trúc Gọn và Bền | `P06` | Gỡ bỏ phần thừa khi mô hình thông minh lên | Khi mô hình ngày càng thông minh, các hướng dẫn, rào chắn hoặc bước trung gian từng dùng cho mô hình cũ có thể trở thành thừa thãi và là gánh nặng, cần chủ động gỡ bỏ | `D4C.2` Rà soát tháo cùm, `D5.1..D5.4` |
| `Ax3` Tự chủ và Ràng buộc (*Làm sao để AI tự làm việc nhưng ít sai hơn, hậu quả nhỏ hơn và dễ khắc phục khi có sự cố?*) | `P07` | Cung cấp đầy đủ thông tin và cơ chế tự kiểm tra | Cung cấp đủ bối cảnh cùng cơ chế tự kiểm tra (như bảng tiêu chí, mẫu tham chiếu hoặc công cụ rà soát) để AI tự biết đúng sai trước khi trả kết quả | `D1.2`, `D1.3`, `D3.3`, `D3.4`, `D8.3` |
| `Ax3` Tự chủ và Ràng buộc | `P08` | Đặt giới hạn rõ ràng cho phạm vi hành động | Thiết kế rào chắn và giới hạn quyền hạn để AI không thể tự khuếch đại lỗi sai; gỡ bỏ hoàn toàn rào chắn dễ dẫn tới rủi ro khó đo đếm | `D5.5`, `D6.3`, `D6.6`, `P5.1` |
| `Ax3` Tự chủ và Ràng buộc | `P09` | Cảnh giác với dữ liệu từ bên ngoài | Khi đọc email, trang web hay tài liệu lạ, AI có thể bị cài cắm câu chữ dẫn chệch hướng hoặc lộ thông tin; khuyến nghị không mặc định tin dữ liệu ngoài là lệnh điều khiển | `D2.1`, `D6.1`, `D6.2`, `P2.2`, `D3C.1` |
| `Ax3` Tự chủ và Ràng buộc | `P10` | Chấp nhận AI có thể sai và lỗi có thể tích lũy | Nhận thức rõ AI không đúng trăm phần trăm; qua nhiều bước chạy nối tiếp, sai lệch nhỏ ban đầu có thể khuếch đại thành hậu quả lớn nên cần dự phòng từ trước | `D4.1`, `D5.5`, `D8.2`, `D3C.5` |
| `Ax3` Tự chủ và Ràng buộc | `P11` | AI không chịu trách nhiệm, con người thì có | AI có thể nhận lỗi và hỗ trợ sửa sai, nhưng người gánh chịu hậu quả cuối cùng về pháp lý, tài chính và uy tín rốt cuộc vẫn là con người | `D3C.2` RACI 4 chủ, `D7.3`, `P5.2` |
| `Ax3` Tự chủ và Ràng buộc | `P12` | Sao lưu dữ liệu theo chuẩn 3-2-1 | Gợi ý duy trì 3 bản sao dữ liệu (1 bản đang dùng, 2 bản dự phòng), lưu trên 2 loại phương tiện khác nhau và giữ ít nhất 1 bản tách biệt vật lý | `D6.5` 0-Delete & Sổ lùi, `P2.1`, `P2.4` |
| `Ax3` Tự chủ và Ràng buộc | `P13` | Lưu vết lịch sử và minh bạch quá trình làm việc | Thiết kế để AI ghi chép lịch sử thao tác, nêu rõ lý do từng quyết định và sao lưu trước các bước thay đổi lớn để dễ lần ngược nguyên nhân và khôi phục | `D7.2`, `D8.1`, `D6.5`, `P1.3` |
| `Ax3` Tự chủ và Ràng buộc | `P14` | Dừng chân trước các quyết định quan trọng | Trước các thao tác khó hoặc không thể rút lại (đăng bài công khai, xóa tệp, thanh toán dịch vụ, gửi tài liệu cho khách), thiết kế để AI dừng chờ con người kiểm tra và quyết định | `D6.4`, `D7.4`, `P1.2`, `D4C.2` |
| `Ax4` Nâng cấp và Huấn luyện (*Làm sao để cải thiện chất lượng của AI qua thời gian?*) | `P15` | Chia nhỏ khi làm sai rồi mở rộng từng bước | Khi AI làm chưa đạt do đầu việc quá lớn hoặc hướng dẫn chưa rõ, gợi ý chia nhỏ bài toán để giảm độ khó, làm chắc từng phần rồi mới mở rộng dần | `D1C.4`, `D5.3`, `D5C.1`, `P5.4` |
| `Ax4` Nâng cấp và Huấn luyện | `P16` | Làm tốt từng phần nền tảng trước khi thêm phần mới | Tập trung cải thiện rõ rệt một yếu tố tại một thời điểm (ngữ cảnh, câu lệnh hoặc mô hình) thay vì lắp hàng loạt thành phần nâng cao cùng lúc để đo đúng tác động | `D1.1`, `D2.1`, `D3.3`, `D5C.2` |
| `Ax4` Nâng cấp và Huấn luyện | `P17` | Chất lượng hơn số lượng | Đưa hàng nghìn trang tài liệu hay hàng trăm mẫu thử thường kém hiệu quả hơn so với một bộ dữ liệu mẫu sạch, chất lượng cao cùng hướng dẫn cô đọng | `D2.3`, `D4C.1`, `D5C.2` |
| `Ax4` Nâng cấp và Huấn luyện | `P18` | Phân vai và chuyên môn hóa khi mở rộng | Khi nâng cấp năng lực mới, tách thành các kỹ năng hoặc trợ lý chuyên biệt có điều hướng theo tình huống thay vì nhồi hết vào một chỗ gây phình bộ nhớ | `D3.2`, `D5.4`, `D4.2` |
| `Ax4` Nâng cấp và Huấn luyện | `P19` | Tích lũy kho dữ liệu kiểm chứng | Thiết kế thói quen lưu các lỗi sai kèm bản sửa đã kiểm chứng làm bộ đề kiểm thử cho các lần nâng cấp sau, giúp phát hiện lỗi lặp lại và đối chiếu bán tự động | `D2C.1`, `D2C.4`, `D2C.5`, `D8.3` |
| `Ax4` Nâng cấp và Huấn luyện | `P20` | Tránh vá tủ (Overfitting) và khái quát hóa cải tiến | Chỉ ghi luật riêng cho các lỗi đặc trưng, phổ biến nhất; còn lại tìm quy luật chung để khái quát hóa tinh gọn hoặc dùng mã lập trình xử lý dứt điểm | `D3.2`, `D4.4`, `D8.4`, `D2C.5`, `D5C.3` |

### 3.2 Khóa 1 Phân rã 8 Dimensions Kỹ thuật AI

Mỗi khía cạnh `D1..D8` phân rã thành các mô-đun Cấp 2 và lá kỹ thuật Cấp 3 có thể cài đặt trực tiếp vào nền tảng tác nhân, đã bổ sung đầy đủ các mảnh ghép còn thiếu qua đối chiếu vi mô.

| Mã | Tên Dimension | Nhánh Cấp 2 | Thành phần Lá Cấp 3 Triển khai Cụ thể |
| :--- | :--- | :--- | :--- |
| D1 | Chọn Model & Tối ưu Lệnh gốc | D1.1 Chọn Mô hình & Khớp Độ khó Nhiệm vụ | Đối chiếu độ khó bài toán với năng lực mô hình (mô hình nhẹ/nhanh cho phân loại thô vs mô hình suy luận sâu cho lập luận phức tạp), tránh dùng mô hình đắt cho việc đơn giản hoặc ép mô hình yếu gánh tác vụ nặng |
| D1 | Chọn Model & Tối ưu Lệnh gốc | D1.2 Diễn đạt Kỳ vọng, Ranh giới & Phản biện Gốc | Viết câu lệnh gốc nêu rõ mục tiêu, đối tượng đọc, bố cục đầu ra, điều kiện loại trừ và chuyển sang yêu cầu phản biện (`Counter-Sycophancy`) làm mốc đối chứng A/B ngay từ Cấp 1 |
| D1 | Chọn Model & Tối ưu Lệnh gốc | D1.3 Từ khóa Kích hoạt & Mô hình Tư duy | Kích hoạt đúng lăng kính tư duy sẵn có trong mô hình (`First Principles`, `Steelman`, `Systems Thinking`, `Pre-mortem`, `Inversion`) để mở khóa lập luận sâu trước khi đóng gói kỹ năng hay công cụ |
| D2 | Ngữ cảnh, Tri thức & Trí nhớ | D2.1 Quy tắc Thường trực & Thứ bậc Lệnh | Hiến chương vận hành, trần kích thước tệp, thứ bậc tin cậy `System > User > External Data`, loại bỏ nhồi booster, chuẩn hóa tỷ lệ 90/10 và trần lấp đầy `95%`, lưu ý thuế token đa ngôn ngữ `10x` và mẫu Level-5 SRL |
| D2 | Ngữ cảnh, Tri thức & Trí nhớ | D2.2 Bản đồ Thư mục & Phân mảnh Namespace | Mục lục chỉ đường, tách vùng sản xuất với nháp, và phân mảnh chỉ mục vector/KG theo độ tin cậy `Verified` vs `Testimony` |
| D2 | Ngữ cảnh, Tri thức & Trí nhớ | D2.3 Truy xuất Tri thức Lai & Đồ thị 3 Tầng | Dual RAG + RRF + Cross-Encoder, Contextual Retrieval 50-100 token, Library Card, KG 3 tầng `Doc-Metagraph-KG`, lọc Hub `DWPC`, YAML Schema, Tabular/Cypher RAG và nhánh khám phá đệ quy `dspy.RLM` cho kho tài liệu lạ |
| D2 | Ngữ cảnh, Tri thức & Trí nhớ | D2.4 Trí nhớ 4 Phần, Vệ sinh & Prefix Cache | Tách `Instructions/Notes/Reported History/Progress`, `Dreaming`, `Self-Notes` xen kẽ, giữ tiền tố KV-Cache `-90%`, `Lost-in-the-Middle` neo 2 đầu, `HistoryEditor`, `Token-Gated Summarizer`, `Semantic Cache` |
| D3 | Kỹ năng & Hợp đồng Đầu ra | D3.1 Cửa Nhận diện Tiệm tiến | Mô tả ngắn chuẩn điều kiện kích hoạt trong 2-3 dòng cho kỹ năng (phạm vi chuẩn sở hữu nạp tiệm tiến kỹ năng), tránh từ khóa mơ hồ gây tranh chấp hoặc bỏ quên |
| D3 | Kỹ năng & Hợp đồng Đầu ra | D3.2 Cẩm nang Nghề & Kỹ năng Biên dịch | Quy trình 3 phần trong gói kỹ năng, thư viện bối cảnh nạp trễ, kỹ năng biên dịch `SKILL.md` ngoại tuyến (chủ sở hữu chuẩn biên dịch kỹ năng) và kiểm thử ưu tiên đè luật cứng |
| D3 | Kỹ năng & Hợp đồng Đầu ra | D3.3 Hợp đồng Cấu trúc, Tách Suy luận & Sửa lỗi | JSON Schema, `Constrained Sampling` hoặc bộ tách hai bước cho suy luận với trích xuất JSON, sắp trường `reasoning` trước `query`, `json5`, giới hạn `max_revisions` và luật chỉnh một đòn bẩy lấy mẫu duy nhất (`Temperature` hoặc `Top-p`) |
| D3 | Kỹ năng & Hợp đồng Đầu ra | D3.4 Trích dẫn Lập trình, Từ chối & Chuẩn Phương thức | Mã nền tự gắn `Sources`, ép trung thực khi không tìm thấy (`Abstention`), chống `Functional Hallucination`, truyền trạng thái `deepcopy` và chọn đúng định dạng bảng/đồ thị/giọng nói |
| D4 | Công cụ, Thực thi Mã & Hộp cát | D4.1 Hợp đồng Công cụ, Đóng An toàn & Tách Lô | Hợp đồng công cụ 4 phần (`< 100` từ điều kiện dùng/loại trừ), **Sổ tay vận hành công cụ/CLI gắn Lõi (Tầng 2B dùng chung `N:1`, tách khỏi Tư duy nghề `D3.2` theo `G15`)**, phân cấp giao diện theo nhóm động từ ý định (`--help` 2 cấp) theo vòng `Observe -> Act -> Verify`, bộ gác cổng thực thi, thiết kế phi trạng thái, `check_fn` đóng an toàn, `TOOL_DEFAULTS`, phân lô `partitionToolCalls`, vá `yieldMissingToolResultBlocks` và lỗi khôi phục `is_error=True` |
| D4 | Công cụ, Thực thi Mã & Hộp cát | D4.2 Chọn Kênh CLI/MCP, ToolSearch & Rút gọn | Nguyên lý **1 Lõi - Đa Cửa (`API/RPC/MCP/MCP App/CLI/Code Mode`)** trong kiến trúc 4 tầng (`Tầng 0..3`) & 4 câu hỏi chọn cửa giao tiếp (cộng Thang 3 Cấp leo thang `CLI/MCP -> Code Mode -> Đặc vụ Phiên dịch` chỉ bật khi chạm ngưỡng `>32K` / lô lớn nhiều bước / dữ liệu ngoài rủi ro), nạp trễ `ToolSearch` và định tuyến công cụ hai tầng theo ngữ nghĩa (`Semantic Top-K`), phân nhánh `Live-State` vs `Hybrid Artifact-Engine`, chuẩn `MRTR`/`ResourceLink <100KB` và trình rút gọn log lấy mẫu tại biên |
| D4 | Công cụ, Thực thi Mã & Hộp cát | D4.3 Công cụ Bất đồng bộ Trong Phiên | Mẫu `MCP Tasks` trả mã chạy + `wait`/`completion_queue`, `report_progress` và hủy tác vụ an toàn trong cùng phiên chạy |
| D4 | Công cụ, Thực thi Mã & Hộp cát | D4.4 Thực thi Mã, DSL Hẹp & Hộp cát Hệ thống | `Code Mode` xử lý lô tất định, DSL hẹp kèm vòng tự sửa lỗi biên dịch, tệp làm kho ngữ cảnh, cô lập `seccomp/gVisor/Firecracker` và hộp cát riêng cho tác nhân điều khiển màn hình GUI / Computer-Use |
| D5 | Vòng chạy, Tự chủ & Điều phối | D5.1 Tầng 1 Cấu trúc Luồng Tất định | 4 mẫu dây chuyền cố định: `Chaining`, `Routing`, `Parallel Fan-out`, `Deterministic Code Pass-off` kèm `[SILENT]` run |
| D5 | Vòng chạy, Tự chủ & Điều phối | D5.2 Hạ tầng Ngủ đông Thức giấc Always-On | Chu kỳ `Sleep-Run`, `Event Inbox` chống trùng, tách `Follow-ups` với `Schedules`, điều tiết tin ra `Outbox` cá nhân (chủ sở hữu chuẩn điều tiết `Outbox` mức tác nhân) và watchdog không hoạt động `5s` |
| D5 | Vòng chạy, Tự chủ & Điều phối | D5.3 Tầng 2 Tự chủ Mục tiêu & Tách Thu thập/Tổng hợp | `queryLoop` với `transition.reason`, `route_attention` tất định, tách pha `Discovery` với pha tổng hợp (chủ sở hữu chuẩn tách pha mục tiêu) và bàn giao chuyển giao phiên |
| D5 | Vòng chạy, Tự chủ & Điều phối | D5.4 Tầng 3 Phối hợp Đa tác nhân & Cô lập Worktree | Điều phối tập trung (`4.4x`) so với vũ đạo phân tán (`17.2x`), bàn giao 3C có kiểu `handoffs`, giới hạn độ sâu `MAX_DEPTH=2`, danh bạ phẳng, `fork` chia sẻ tiền tố, đồng thuận `0.8`/MoA, tìm kiếm tiến hóa meta-agent và `worktree` |
| D5 | Vòng chạy, Tự chủ & Điều phối | D5.5 Ngân sách Cây Tác nhân & Ngắt Vòng lặp | `IterationBudget` tách ngân sách thử lại và suy luận, ngưỡng đình trệ `>=0.85` cosine hoặc `<0.05` cải thiện, luật dừng vòng tròn, phân bổ ngân sách suy luận thích ứng (`temp=1`, `>=16K`, cấm ép CoT lên mô hình suy luận) và cổng chặn chi phí trước khi gọi công cụ đa phương thức đắt tiền (`$0.05` ảnh trước `$0.50-$2.00` video) |
| D6 | Rào chắn An toàn, Định danh & Hooks | D6.1 Tường lửa Ngữ cảnh, Trí nhớ & Sổ Đọc Blast-Radius | 6 làn / 8 tầng tin cậy, chặn `Lethal Trifecta`, lọc chính sách trước xếp hạng vector nội bộ (`Policy-before-vector` cho tác nhân cá nhân), phòng thủ tiêm lệnh thị giác qua ảnh GUI, sổ đọc chống nhiễm độc và xóa dấu vết ẩn (`Tombstoning`) |
| D6 | Rào chắn An toàn, Định danh & Hooks | D6.2 Cổng Ý định, Chống Rò rỉ & Lọc Đầu ra LLM02 | `Intent Contract`, thu hẹp đơn điệu `OPA/Cedar`, bộ phân loại an toàn, lưới chặn xuất `secret://` và làm sạch đầu ra `html.escape`/tham số hóa SQL |
| D6 | Rào chắn An toàn, Định danh & Hooks | D6.3 Chuỗi Cung ứng ML-BOM, SCA & Định danh Riêng | Khai báo `CycloneDX 1.5 ML-BOM`, quét `SCA/CVE`, ưu tiên `Safetensors` và `Sigstore/SLSA`, vỏ định danh 7 phần và tách quyền từng tác nhân ở mức phiên cục bộ |
| D6 | Rào chắn An toàn, Định danh & Hooks | D6.4 Hooks, Proxy Khóa & Chống TOCTOU | `Signed Action Digest` (chủ sở hữu chuẩn chữ ký băm chống tráo lệnh), trộn 8 tầng chính sách hot-reload, proxy tiêm khóa và trì hoãn `Deferred Tool Calls` |
| D6 | Rào chắn An toàn, Định danh & Hooks | D6.5 Sổ Lùi, Khóa Chống Trùng & Cách ly 0-Delete | `Stage-Before-Act`, nhật ký bù trừ `effect-ledger`, `fork-before-fix`, `Idempotency Ledger` và quy tắc bất biến `0-Delete` |
| D6 | Rào chắn An toàn, Định danh & Hooks | D6.6 Cầu chì Runtime, Thang Ngắt 0-4 & Chống DoW | Thang ngắt 5 cấp `0-4`, áp lực ngược `Back-pressure`, cầu chì chống `Denial of Wallet` đơn lẻ bằng giới hạn tốc độ, `max_tokens` và theo dõi ngân sách runtime |
| D7 | Giao diện Người AI & Kiểm soát Chung | D7.1 Điểm Chạm Phi Hội thoại & Tín hiệu Ý định | 4 mẫu khám phá, 3 kênh ý định `Implicit/CARE/Direct Manipulation`, thanh bên/toàn trang, `Promptbooks` và `[Item Tag]` |
| D7 | Giao diện Người AI & Kiểm soát Chung | D7.2 Minh bạch Kế hoạch, Lái & Hoàn tác Nhánh | `Reveal-the-Plan`, sửa truy vấn trước khi chạy, nút `Start/Pause/Stop`, khôi phục theo nhánh không phá hủy kiểu Git/Docs, giữ phương án dự phòng thủ công và sửa lỗi ác cảm thuật toán bằng chỉnh sửa nhẹ |
| D7 | Giao diện Người AI & Kiểm soát Chung | D7.3 Thanh Trượt Tự chủ, Canvas & Hiệu chỉnh Niềm tin | Thanh trượt tự chủ 3 mức, `Canvas & Grounded Citations`, báo giá/quota trước khi chạy, cấm hiện `%` tin cậy giả, `Cognitive Forcing Functions` và cấm vẽ dải Bollinger động lên SLA thay bằng dự báo xu hướng định hướng |
| D7 | Giao diện Người AI & Kiểm soát Chung | D7.4 Thẻ Duyệt Typed Interrupts & Chống Mệt mỏi Quyền | Giao diện hiển thị `Decision Packet` và `Typed Interrupts` (`approve/edit/reject/respond`, `Mad Lib UI`, hoặc chuẩn `Elicitations/MCP Apps`) dựa trên chữ ký băm từ `D6.4`, kèm phân vùng chống mệt mỏi |
| D7 | Giao diện Người AI & Kiểm soát Chung | D7.5 Trải nghiệm Độ trễ Tính toán & Phục hồi Giữa Dòng | 3 tầng tiến độ `Overview/Detail/Audit`, 6 nhóm độ trễ và giữ kết quả từng phần qua checkpoint |
| D8 | Quan sát Lõi & Tự tiến hóa | D8.1 Cảm biến Dấu vết, Evidence Envelope & Che PII | Gắn `chainId`, đóng gói băm `Evidence Envelope`, che `PII` trước khi phát (`Redact-Before-Emission`), phát hiện lỗi im lặng và cô lập khỏi kho eval |
| D8 | Quan sát Lõi & Tự tiến hóa | D8.2 Phản hồi Ẩn, Thử nghiệm Sống & Drift Telemetry | Thu dấu vết thất bại `failed_trajectories`, phát hiện diễn đạt lại (`FITS`), chỉ số trôi `PSI > 0.25`, ảo giác `> 5%` và điều hướng lưu lượng sống bằng `Bayesian Bandits` |
| D8 | Quan sát Lõi & Tự tiến hóa | D8.3 Tự Tiến hóa Phi tham số & Khai thác Kỹ năng | `Reflexion`, `ExpeL`, `KNNFewShot`, gom cụm `>= 3` ca lỗi lặp thành đề xuất kỹ năng mới gửi sang `D3.2` và `D6.1`/`DC2` duyệt |
| D8 | Quan sát Lõi & Tự tiến hóa | D8.4 Biên dịch Đa Điểm, Cấu trúc Flex & Chống Nịnh bợ | `DSPy/GEPA` đa điểm kèm tiến hóa cấu trúc đồ thị `Flex`, khóa chống vòng lặp nịnh bợ và chỉ xuất bản nháp chờ `DC2` nghiệm thu |

### 3.3 Khóa 1 Phân rã 5 Disciplines Hành động Con người

Mỗi kỷ luật `DC1..DC5` mô tả nghi thức làm việc định kỳ và cổng ra quyết định bắt buộc do con người nắm giữ.

| Mã | Tên Discipline | Nhánh Cấp 2 | Nghi thức & Chuẩn Đánh giá Cấp 3 |
| :--- | :--- | :--- | :--- |
| DC1 | Đóng khung Bài toán & Giá trị | D1C.0 Khám phá Thực địa, Storyboard & 4-in-a-Box | Sàng lọc khả thi 5 cờ đỏ, quan sát hiện trường kiểu kính ngắm, vẽ storyboard kịch bản lỗi và phối hợp nhóm 4 vai trò trước khi viết đặc tả |
| DC1 | Đóng khung Bài toán & Giá trị | D1C.1 Bộ Lọc Không Dùng AI | Kiểm tra 5 luật trước khi dựng tác nhân: nếu giải được bằng SQL, quy tắc tĩnh hay mã tất định thì không gọi mô hình ngôn ngữ |
| DC1 | Đóng khung Bài toán & Giá trị | D1C.2 Ma trận Giá trị, Kinh tế Đơn vị & Tiêu chí Dừng | Tính giá trị `TP/TN/FP/FN`, dự trù hệ số lặp `10-20x` cộng `+30%` chi phí phối hợp và ký cam kết `Kill Criteria` nếu trượt ngưỡng |
| DC1 | Đóng khung Bài toán & Giá trị | D1C.3 Chuẩn MVQ & Tài liệu ARD | Chốt ngưỡng Chất lượng Tối thiểu Khả dụng (`MVQ`) và bản Đặc tả Yêu cầu Tác nhân (`ARD`) làm hợp đồng nghiệm thu |
| DC1 | Đóng khung Bài toán & Giá trị | D1C.4 Thử nghiệm Wizard-of-Oz, RITE & Spike | Mô phỏng thủ công kết hợp `Python Notebook Spike` thử nghiệm nhanh trên 9-12 người qua 3-4 vòng trước khi dựng khung điều phối |
| DC2 | Kiểm thử & Nghiệm thu Độc lập | D2C.1 Sở hữu Cổng Eval Độc lập | Chỉ định người/đội giữ cổng độc lập tách hoàn toàn khỏi người viết prompt và mô-đun `D8`, giữ khóa cứng tập kiểm thử |
| DC2 | Kiểm thử & Nghiệm thu Độc lập | D2C.2 Hiệu chỉnh Giám khảo, Rubric 8 Bước & Chống Thiên lệch | Chấm theo bảng tiêu chí 8 bước trước khi chốt Đạt/Trượt, kiểm soát thiên lệch tự khen (`+10-25%`), vị trí và độ dài, định cỡ mẫu thống kê, `Cohen Kappa >= 0.6`, hiệu chỉnh `Rogan-Gladen` và bỏ phiếu `LLM-as-Jury` |
| DC2 | Kiểm thử & Nghiệm thu Độc lập | D2C.3 Phân tích Lỗi Ba Vực Sâu, Giám khảo Thị giác & Mẫu 50/30/20 | Xử lý `Gulf of Specification` trước khi viết test, lấy mẫu 50% lỗi / 30% do dự / 20% ngẫu nhiên, gán nhãn `Open -> Axial Coding`, và cổng `Vision Judge` soi ảnh kết xuất thật chặn ảo giác tự tin (`19%`) |
| DC2 | Kiểm thử & Nghiệm thu Độc lập | D2C.4 Bộ Thử Mù 60/40, Đa Lượt, Quỹ đạo & Đối kháng | Câu tự nhiên 60/40 bẫy, sinh test hai bước theo trục trực giao, chấm điểm quỹ đạo từng phần (`0.3` cho bước giữa bịa), `Transition Failure Heatmap` (chủ sở hữu chuẩn phân tích lỗi chuyển trạng thái), `RAG Recall@k/NDCG@k` và kiểm thử ngoại lệ nhân văn `Clawsona` |
| DC2 | Kiểm thử & Nghiệm thu Độc lập | D2C.5 Phòng sạch, Quét Nhiễm Đề 13-Gram & Ratchet | Chống lọt vết `D8` vào tập test, quét nhiễm dữ liệu `13-gram` và độ bất ngờ thấp, đối chứng Shadow Mode, `TDAD` và `Quality Ratchet` |
| DC3 | Quản trị Rủi ro, Bảo mật & Giám sát | D3C.1 Phân loại Dữ liệu 10 Tầng & Phê duyệt Vùng Mô hình | Gắn nhãn dữ liệu từ công khai đến bí mật tối cao (`+ Unknown`) và ký duyệt kết nối vào 5 vùng mô hình tin cậy trước khi cấp truy cập |
| DC3 | Quản trị Rủi ro, Bảo mật & Giám sát | D3C.2 Ma trận RACI Hai Tầng & Giới hạn Vùng Nổ | Chỉ định 4 chủ sở hữu có tên, phân định trách nhiệm người duyệt theo bảng `Reversibility x Blast Radius` và 3 cấp rủi ro |
| DC3 | Quản trị Rủi ro, Bảo mật & Giám sát | D3C.3 Mô hình Đe dọa ASI/MAESTRO & Kiểm Thiên lệch | Lập mô hình đe dọa theo `OWASP ASI`, `CSA MAESTRO` 7 tầng, 5 ranh giới tin cậy, tổ chức `AI Red Teaming` và kiểm thử thiên lệch/lệ thuộc quá mức |
| DC3 | Quản trị Rủi ro, Bảo mật & Giám sát | D3C.4 Thẩm định Nguồn & Diễn tập Ngắt Khẩn cấp | Thẩm định nhà cung cấp và độ an toàn trọng số trước cài đặt plugin/MCP mới, diễn tập 5 kịch bản SRE kích hoạt cầu chì ngắt |
| DC3 | Quản trị Rủi ro, Bảo mật & Giám sát | D3C.5 Giám sát Rủi ro Liên tục, Sổ Rủi ro & Hậu kiểm | Duy trì `AI Risk Register` sống, rà mẫu cảnh báo `SIEM/UEBA` bắt lỗi "chạy xanh nhưng sai", giữ tỷ lệ báo động giả `< 10%` và hậu kiểm sự cố |
| DC4 | Bảo trì, Tháo cùm & Chống trôi | D4C.1 Kiểm toán Vệ sinh Ngữ cảnh & 7 Dạng Quên | Rà soát rác ngữ cảnh, thanh lọc ký ức theo 7 dạng quên có chủ đích và kiểm tra 4 hàng đợi cách ly nhiễm độc trước khi khôi phục |
| DC4 | Bảo trì, Tháo cùm & Chống trôi | D4C.2 Rà soát Tháo cùm, Ngưỡng 12/32K & Giữ 3 Rào | Áp dụng 5 mẫu tháo cùm (kèm bẫy `Resource Starvation 41% -> 100%` ở sàn `40K` token), giữ ngưỡng `< 12` công cụ và `< 32K` ngữ cảnh dùng 1 tác nhân, cắt tỉa công cụ (`124 -> 3`), giữ bất biến 3 rào cấm tháo và nới dần cổ chai duyệt (chủ sở hữu chuẩn nới cổ chai bằng chứng cứ) |
| DC4 | Bảo trì, Tháo cùm & Chống trôi | D4C.3 Ghim Phiên bản, Chống Trôi Tiêu chí & Thui Chột | Ghim mã mô hình ổn định, hiệu chỉnh trôi tiêu chí người chấm bằng `10-15` mẫu neo, kiểm tra lại sau `~6` tháng hoặc khi đổi nhà cung cấp, chống mất nghề |
| DC4 | Bảo trì, Tháo cùm & Chống trôi | D4C.4 Bài học Hai Luồng & Bàn giao Tổ chức | Tách nhật ký bài học luồng kỹ thuật và luồng nghiệp vụ, chuẩn hóa quy trình giao ca tri thức liên phiên và giữa nhân sự |
| DC5 | Dạy Máy & Đào tạo Liên tục | D5C.1 Phỏng vấn SME Think-Aloud & Giáo trình ZPD | Phỏng vấn chuyên gia 30 phút vừa làm vừa nói ra đặc tả 11 mục, chia nhỏ bài khó theo Vùng Phát triển Gần (`ZPD`) |
| DC5 | Dạy Máy & Đào tạo Liên tục | D5C.2 Thang Phi-tham số, Làm sạch 4 Bước & Chống Sụp đổ | Bắt buộc đi theo thang RAG/Phi-tham số trước fine-tune, cấm vá prompt mò, làm sạch dữ liệu 4 bước, tạo ca đối kháng và chống `Model Collapse` |
| DC5 | Dạy Máy & Đào tạo Liên tục | D5C.3 Gia cố Giám khảo, Ghép Trọng số & Chưng cất SLM | Khóa luật gia cố giám khảo trước tối ưu bộ sinh, quyết định ghép trọng số (`SLERP/TIES/DARE` tỉa `20%`) hoặc vòng `SFT/LoRA -> DPO -> RLVR` hay chưng cất `SLM` qua cổng `DC2` |

### 3.4 Khóa 2 Phân rã 5 Pillars Hệ điều hành Doanh nghiệp

Mỗi trụ cột `P1..P5` mở rộng năng lực cá nhân thành hạ tầng doanh nghiệp, tôn trọng ranh giới giữa vận hành nghiệp vụ (`P1`), nền tảng kỹ thuật xây dựng (`P4`), và quy mô dữ liệu/tổ chức (`P2, P3, P5`).

| Mã | Tên Pillar | Nhánh Cấp 2 | Năng lực Doanh nghiệp Cấp 3 |
| :--- | :--- | :--- | :--- |
| P1 | Trải nghiệm Con người & Trạm Duyệt | P1.1 Bảng Điều hành Nghiệp vụ, Kanban & Chống Một Cửa | Giao diện giám sát trạng thái việc cho quản lý nghiệp vụ, tách hẳn DevEx 2 tầng và tránh bẫy gom nhồi "Single Pane of Glass" |
| P1 | Trải nghiệm Con người & Trạm Duyệt | P1.2 Trạm Duyệt Tập trung & Điều tiết Mệt mỏi | Gom lệnh nhạy cảm toàn công ty về 1 hộp thư duyệt (`20% -> 40%+` tự duyệt theo ngưỡng nới từ `DC4.2` sau `750` ca chuẩn) và ngưỡng cảnh báo chống `Brain Fry` |
| P1 | Trải nghiệm Con người & Trạm Duyệt | P1.3 Hồ sơ Vụ việc & Bảng Ghim Doanh nghiệp | Lưu bối cảnh đa phòng ban kèm bằng chứng trích dẫn trên màn hình `Case File + Pinboard` (chủ sở hữu chuẩn hồ sơ vụ việc đa người dùng) |
| P1 | Trải nghiệm Con người & Trạm Duyệt | P1.4 Giao tiếp Đa kênh & Điều phối Kênh Tổ chức | Hợp nhất luồng trao đổi qua Slack, Teams, Email, CRM và đấu nối về hàng đợi điều tiết thông báo doanh nghiệp |
| P2 | Xương sống Dữ liệu, Đồ thị & Kiểm toán | P2.1 Sẵn sàng Dữ liệu, 3 Báu vật & SLA Tươi mới | Bảo vệ toàn vẹn 3 tài sản lõi (Prompt, SHA-256 RAG, History), chuẩn chất lượng dữ liệu DAMA 6 chiều và phân tầng tươi mới `1h/24h/tuần` |
| P2 | Xương sống Dữ liệu, Đồ thị & Kiểm toán | P2.2 RAG Đa Người dùng ACL/ABAC & KG Tổ chức | Tìm kiếm lai kiểm tra quyền `ACL/ABAC` đa người dùng trước khi xếp hạng kết quả, kết hợp Đồ thị Tri thức toàn doanh nghiệp |
| P2 | Xương sống Dữ liệu, Đồ thị & Kiểm toán | P2.3 Trí nhớ 4 Tầng, Quên Lịch sự & Kho Suýt Lỗi | Tách 4 tầng nhớ doanh nghiệp, cơ chế `Graceful Amnesia` hết hạn theo ngữ cảnh và kho `Near-Miss ReasoningBank` học từ ca suýt lỗi |
| P2 | Xương sống Dữ liệu, Đồ thị & Kiểm toán | P2.4 Nhật ký WORM 7 Năm & Quyền Xóa GDPR | Lưu nhật ký quyết định bất biến 7 năm phục vụ tái hiện sự cố pháp lý, hỗ trợ xóa mã hóa `< 90` giây khi có yêu cầu |
| P3 | Hạ tầng, Mô hình & Kinh tế Suy luận | P3.1 AI Gateway, Định tuyến Chi phí & Cổng AP2/A2A | Chọn `Direct/Gateway/Self-Host`, định tuyến động trên chênh lệch giá `75x-125x`, `5` bậc tiêu thụ (`Standard/Priority/PTU/Flex/Batch`), kiểm soát bẫy `thinking-token`, dọn chữ ký suy luận khi đổi hãng (`stripSignatureBlocks`) và cổng liên doanh nghiệp `A2A/AP2/UCP` |
| P3 | Hạ tầng, Mô hình & Kinh tế Suy luận | P3.2 Vật lý Suy luận, Kiến trúc 3 Dây & Tự DDoS | Tối ưu `Goodput`, `TTFT < 400ms`, tách `Prefill-Decode`, kiến trúc lai `3-Wire` (`WebRTC` thoại biên + `HTTP/SSE` công cụ + Message Bus GPU), `gVisor/Firecracker`, và kìm nổ fan-out tránh `Self-DDoS` toàn cụm (chủ sở hữu chuẩn chống tự làm sập cụm) |
| P3 | Hạ tầng, Mô hình & Kinh tế Suy luận | P3.3 Thực thi Bền vững, Multi-LoRA & Đích SLM | Hạ tầng bền bỉ chịu khởi động lại (`Temporal/CRIU`), phục vụ đa `Multi-LoRA` và đích triển khai `SLM` (`70B -> 9B`) chưng cất từ `DC5`/`D8` |
| P3 | Hạ tầng, Mô hình & Kinh tế Suy luận | P3.4 AI FinOps & Trần Ngân sách Liên Tầng | Theo dõi chi phí suy luận theo phòng ban/quy trình, đặt trần ngân sách mạng lưới và phân bổ `Quota` động |
| P4 | Phát hành, Đường nhựa & Vận hành Ngày 2 | P4.1 Đường nhựa Paved Road 30 Phút & Kho Tập trung | Khuôn mẫu dựng tác nhân trong 30 phút, kho tập trung quản lý tác nhân/kỹ năng/MCP chặn lan tràn công cụ và coi hạ tầng như sản phẩm nội bộ |
| P4 | Phát hành, Đường nhựa & Vận hành Ngày 2 | P4.2 Đơn vị Agent Quantum & CI/CD Hai Làn | Đóng gói `Agent Quantum`, tách làn CI/CD tốc độ cao khỏi làn kiểm định nặng (chủ sở hữu chuẩn đường ống phát hành) và kiểm soát `Specification Boost` |
| P4 | Phát hành, Đường nhựa & Vận hành Ngày 2 | P4.3 GitOps Manifest & Hợp đồng Đôi BOM | Khai báo toàn bộ tác nhân và khai thác chuỗi cung ứng GitOps kèm kiểm định song song danh mục phần mềm `SBOM` và mô hình `ML-BOM` |
| P4 | Phát hành, Đường nhựa & Vận hành Ngày 2 | P4.4 Chuẩn OTel GenAI, Đảo Canary & EvalOps Tổ chức | Thu `OpenTelemetry GenAI` và vòng lặp ẩn danh `Clio`, tách `AgentOps` với bảng điều hành `EvalOps` tự động (`100/5/1` kế thừa phán quyết từ `DC2`), Canary/Chaos/Sunsetting |
| P5 | Quản trị, Pháp lý & Mô hình Tổ chức | P5.1 Vành đai VPC-SC, SPIFFE & Chống Rửa Quyền | Vành đai thoát dữ liệu 1 chiều `VPC-SC`, chứng chỉ ngắn hạn cấp tổ chức `SPIFFE/SPIRE` và ủy quyền `OCAP/DCT` chống mượn quyền |
| P5 | Quản trị, Pháp lý & Mô hình Tổ chức | P5.2 RACI Tầng 2, EU AI Act & Ngắt 3 Tầng | RACI 2 tầng với 4 chủ sở hữu có tên, tuân thủ `EU AI Act`/`NIST AI RMF`, phân định trách nhiệm pháp lý và ngắt khẩn cấp 3 tầng |
| P5 | Quản trị, Pháp lý & Mô hình Tổ chức | P5.3 Tổ chức Nền tảng Phân tán & Văn hóa Thực thi | Mô hình Trung tâm-Phân tán, Biệt đội AI tỷ lệ `1:3-5`, 4 phân khúc niềm tin, `Culture-as-Code`, hackathon đào tạo lại và gắn HR chống trôi tổ chức |
| P5 | Quản trị, Pháp lý & Mô hình Tổ chức | P5.4 Chuyển đổi Brownfield, DORA & 3 Cổng Tốt nghiệp | Đưa tác nhân vào hệ thống di sản 4 bước theo mẫu `Strangler Fig`, lọc nghẽn cổ chai bằng `DORA Paradox` thoát bẫy PoC và mở tự chủ qua 3 Cổng Tốt nghiệp |

### 3.5 Bảng Ánh xạ 1 Phần 1 Toàn bộ 84 Đường dẫn Hiện có và Lộ trình Bài viết

Bảng dưới đây đối khớp 100 phần trăm toàn bộ `84` `slug` hiện có trong `build_site.py` về đúng ngăn thuộc Khung `4x20 | 8-5-5`, đồng bộ hoàn toàn với mã kiểm định Z3 V4.5 (`D1 = 2`, `D5 = 14`, `D6 = 6`, `Benchmark = 3`, 0 sót, 0 trùng).

| Nhóm Đích V4.5 | Số lượng Bài | Danh sách Slug Hiện có Ánh xạ Tương ứng | Tình trạng và Lộ trình Hoàn thiện |
| :--- | :--- | :--- | :--- |
| Nền tảng & Triết lý | 3 | `nen-tang-ipo`, `tong-quan`, `triet-ly-4x11-nguyen-ly` | Đã hoàn thiện bài Triết lý 4 Nhóm Nguyên lý – 20 Lời khuyên cụ thể (`3-3-8-6`) và Bản đồ 8-5-5 |
| D1 Chọn Model & Tối ưu Lệnh gốc | 2 | `khoi-diem-chatbot`, `khoi-diem-phu-luc-tu-khoa` | Đã chuẩn hóa thành Chiều 1 / Cấp 1 Chọn Model, Tối ưu Lệnh gốc và Kho từ khóa tư duy (`D1.1..D1.3`) |
| D2 Ngữ cảnh & Trí nhớ | 4 | `khia-canh-1`, `khia-canh-1-quy-tac-thuong-truc`, `khia-canh-1-ban-do-thu-muc`, `khia-canh-1-tri-nho-dai-han` | Thêm Thứ bậc lệnh, Contextual/GraphRAG DWPC, HistoryEditor và Prompt Cache |
| D3 Kỹ năng & Hợp đồng | 5 | `khia-canh-2`, `khia-canh-2-cua-nhan-dien`, `khia-canh-2-kho-tri-thuc`, `khia-canh-2-khuon-mau-chuan`, `khia-canh-2-so-bay-loi-nghe` | Thêm tách trích xuất JSON hai bước, json5 repair, Abstention và State-Chaining |
| D4 Công cụ & Hộp cát | 4 | `khia-canh-3`, `khia-canh-3-bay-nhom-cong-nang`, `khia-canh-3-ket-noi-cong-cu`, `khia-canh-3-phu-luc-13-cong-cu` | Thêm Tool Contract/Orphan Healing, ToolSearch/MRTR, Async Wait, Code DSL Sandbox |
| D5 Điều phối 3 Tầng | 14 | Toàn bộ `khia-canh-4*`, `khia-canh-5*`, `khia-canh-6*` và `an-toan-luat-dung-vong-tron` | Cấu trúc thành 3 tầng rõ rệt kèm Sleep-Run, Inbox/Outbox, route_attention, Tree Budget |
| D6 Rào chắn & Hooks | 6 | `an-toan-cong-duyet-nhap`, `an-toan-so-lui-khong-xoa-cung`, `an-toan-chong-trung-va-giu-nhap`, `an-toan-canh-bao-loi-im-lang`, `an-toan-cau-chi-va-nhip-chay`, `an-toan-cau-chi-doi-huong` | Thêm Firewall, Output LLM02, TOCTOU Digest, Tombstoning và Kill-Switch 0-4 |
| D7 Giao diện Người AI | 5 | `chieu-6-giao-dien-nguoi-ai`, `chieu-6-diem-cham-ngoai-chat`, `chieu-6-minh-bach-ke-hoach`, `chieu-6-thanh-truot-tu-chu`, `chieu-6-the-duyet-do-tre` | Đã xuất bản đủ 5 bài `D7.1..D7.5` gồm Reveal-the-Plan, Canvas, Typed Interrupts và Async Latency UX |
| D8 Quan sát & Tự tiến hóa | 3 | `an-toan-nhat-ky-truy-vet`, `chieu-7-dau-vet-phan-hoi-an`, `chieu-7-tu-tien-hoa-tach-cong` | Đã xuất bản đủ 3 bài phủ Evidence Envelope, Redact PII, Drift Heatmap, Reflexion/ExpeL, DiscoverSkill, GEPA |
| DC1 Đóng khung Giá trị | 3 | `ky-luat-1-khao-sat-khong-ai`, `ky-luat-1-ma-tran-gia-tri`, `ky-luat-1-thu-nghiem-mo-phong` | Đã xuất bản 3 bài phủ Field Discovery/Storyboard, No-AI Filter, Unit Economics 10-20x & Kill Criteria, MVQ/ARD, RITE |
| DC2 Kiểm thử Độc lập | 6 | Toàn bộ `kiem-dinh-*` | Nâng cấp Rogan-Gladen/Kappa, LLM-as-Jury, Three Gulfs + 50/30/20, Multi-turn RAG và Trace-to-Eval Guard |
| DC3 Quản trị Rủi ro | 2 | `an-toan-tach-du-lieu-rieng-tu`, `an-toan-ba-muc-rui-ro` | Thêm 10-Tier Data, 4-Owner RACI, MAESTRO / AI Security Red Teaming, SRE Drills và SIEM Risk Register |
| DC4 Bảo trì & Tháo cùm | 4 | Toàn bộ `bao-tri-*` | Thêm 7 dạng quên, Unhobbling & Tool Pruning, Criteria/Provider Drift và Anti-Deskilling |
| DC5 Dạy Máy Liên tục | 3 | `ky-luat-5-phong-van-chuyen-gia`, `ky-luat-5-bien-ca-loi-du-lieu`, `ky-luat-5-gia-co-giam-khao` | Đã xuất bản 3 bài phủ Think-Aloud SME, Nonparametric-First, 4-Step Cleaning & Model Collapse, Judge-First SLM |
| Đối chứng & Hồ sơ Quy mô | 3 | `doi-chung-khung-4x11-anthropic-oreilly`, `doi-chung-10-su-co-thuc-dia`, `doi-chung-3-ho-so-quy-mo` | Đã xuất bản 3 bài đối chứng Anthropic/O'Reilly, 27 nỗi đau thực địa (`1->N`) và 3 hồ sơ quy mô |
| Khóa 2 Tổng quan | 1 | `khoa-2-tong-quan` | Cập nhật bản đồ 5 Pillars |
| P1 Trải nghiệm Con người | 4 | `khoa-2-dashboard-dieu-hanh`, `khoa-2-kanban-todo-chung`, `khoa-2-tram-duyet-tap-trung`, `khoa-2-giao-tiep-da-kenh` | Thêm Case File + Pinboard, HOTL Trust Auto-Approval (`750` ca) và Anti-Brain-Fry |
| P2 Dữ liệu & Kiểm toán | 2 | `khoa-2-da-nguoi-dung-va-kho-noi-bo`, `khoa-2-do-thi-tri-thuc-kiem-toan` | Đã tách RBAC sang P5; phủ 3 Crown Jewels, ACL RAG, Enterprise KG, Graceful Amnesia, WORM/GDPR |
| P3 Hạ tầng & FinOps | 4 | `khoa-2-dinh-tuyen-da-mo-hinh`, `khoa-2-giam-sat-mo-hinh-va-quota`, `khoa-2-dau-tu-ha-tang-phan-cung`, `khoa-2-thuc-thi-ben-vung` | Thêm Inference Physics, MicroVM & Self-DDoS Cap, Managed vs Custom, A2A/AP2 Gateway và FinOps |
| P4 Đường nhựa & Ngày 2 | 3 | `khoa-2-giam-sat-phan-cung-24-7`, `khoa-2-duong-nhua-30-phut`, `khoa-2-quan-sat-kiem-dinh-tu-dong` | Đã xuất bản đủ 3 bài phủ Paved Road 30-Min, Central MCP Registry, Agent Quantum, CI/CD 2 làn, OTel + EvalOps Pyramid |
| P5 Tổ chức & Pháp lý | 3 | `khoa-2-vanh-dai-dinh-danh-tac-nhan`, `khoa-2-phap-ly-ngat-ba-tang`, `khoa-2-doi-nen-tang-he-thong-cu` | Đã xuất bản đủ 3 bài phủ VPC-SC, SPIFFE/OCAP, RACI 4 Chủ sở hữu, EU AI Act, Central-Federated và Brownfield |

### 3.6 Bảng Khóa Đơn Chủ Sở Hữu cho 15 Cặp Giao Thoa

Bảng dưới đây gán đúng **1 chủ sở hữu chuẩn** cho mỗi khái niệm từng bị trùng lặp giữa `D`, `DC` và `P` trong Đường đua 1 và chuẩn App-Wrapper; mọi ngăn khác chỉ trỏ tham chiếu chứ không tự định nghĩa lại cơ chế.

| Mã Cặp | Cơ chế Dễ Trùng Lặp | Chủ Sở Hữu Chuẩn | Ngăn Tham Chiếu | Luật Phân Tách Ranh Giới |
| :--- | :--- | :--- | :--- | :--- |
| G01 | Hàng đợi điều tiết tin ra `Outbox` | `D5.2` | `P1.4` | `D5.2` sở hữu thuật toán điều tiết và hàng đợi ra; `P1.4` đấu nối các kênh Slack, Teams, Email, CRM vào cùng hàng đợi đó |
| G02 | Lọc chính sách trước vector `Policy-Before-Vector` | `D6.1` | `P2.2` | `D6.1` khóa rào lọc nội bộ cho trí nhớ tác nhân; `P2.2` mở rộng sang kiểm tra quyền `ACL/ABAC` đa người dùng toàn công ty |
| G03 | Màn hình hai ngăn `Case File + Pinboard` | `P1.3` | `D7.5` | `P1.3` sở hữu giao diện hồ sơ vụ việc đa người dùng; `D7.5` chỉ giữ giao diện tiến độ độ trễ 3 tầng và lưu checkpoint giữa dòng |
| G04 | Định danh tác nhân & `SPIFFE/OCAP` | `D6.3` | `P5.1` | `D6.3` giữ định danh 7 phần và tách quyền cục bộ từng tác nhân; `P5.1` sở hữu chứng chỉ ngắn hạn cấp tổ chức `SPIFFE/SPIRE` và vành đai `VPC-SC` |
| G05 | Chặn nổ vòng lặp `Self-DDoS` | `P3.2` | `D6.6` | `D6.6` giữ cầu chì ngắt `0-4` và giới hạn ví đơn lẻ; `P3.2` sở hữu kìm nổ fan-out tránh tự làm sập cụm suy luận doanh nghiệp |
| G06 | Bản đồ nhiệt lỗi chuyển trạng thái | `D2C.4` | `D8.2` | `D8.2` xuất dấu vết thô; `D2C.4` sở hữu nghi thức phân tích và đọc bản đồ nhiệt lỗi chuyển trạng thái |
| G07 | Hội đồng chấm `LLM-as-Jury` | `D2C.2` | `P4.4` | `D2C.2` định chuẩn bỏ phiếu hội đồng và chống thông đồng; `P4.4` chỉ vận hành bảng điều khiển tự động hóa `EvalOps` |
| G08 | Biên dịch so với khai thác `SKILL.md` | `D3.2` | `D8.3` | `D8.3` gom cụm `>= 3` ca lỗi thành bản nháp đề xuất; `D3.2` giữ bản kỹ năng chính thức đã biên dịch và kiểm thử ưu tiên |
| G09 | Tập test khóa cứng vs bộ biên dịch | `D2C.1` | `D8.4` | `D2C.1` giữ khóa tách biệt tập kiểm thử; `D8.4` chỉ được sinh đề xuất tối ưu trên tập huấn luyện và kiểm chứng |
| G10 | Nới lỏng cổ chai duyệt `HITL -> HOTL` | `D4C.2` | `P1.2` | `D4C.2` giữ nghi thức rà bằng chứng để quyết định nới ngưỡng; `P1.2` thực thi tự duyệt theo ngưỡng trên trạm duyệt doanh nghiệp |
| G11 | Tách pha thu thập với ngưỡng đình trệ | `D5.3` | `D5.5` | `D5.3` điều khiển tách pha thu thập và tổng hợp; `D5.5` giữ cầu chì ngân sách thử lại và ngưỡng đình trệ toán học |
| G12 | Chữ ký `Signed Action Digest` vs `Decision Packet` | `D6.4` | `D7.4` | `D6.4` tính toán và xác thực chữ ký băm chống tráo lệnh; `D7.4` chỉ hiển thị gói quyết định cho người dùng bấm duyệt |
| G13 | `CI/CD` Hai Làn so với `GitOps BOM` | `P4.2` | `P4.3` | `P4.2` chạy đường ống kiểm thử hai làn; `P4.3` giữ hồ sơ khai báo `GitOps` và danh mục `SBOM/ML-BOM` |
| G14 | Phạm vi nạp tiệm tiến | `D3.1` | `D4.2` | `D3.1` giữ cửa nhận diện kỹ năng 2-3 dòng; `D4.2` giữ nạp trễ danh mục công cụ qua `ToolSearch` và định tuyến ngữ nghĩa |
| G15 | Tư duy nghề vs Sổ tay vận hành công cụ | `D3.2` | `D4.1` | `D3.2` sở hữu Tư duy nghề nghiệp độc lập (`Cognitive Domain Craft`); `D4.1` sở hữu Sổ tay vận hành công cụ/CLI gắn Lõi (`App Operation Manual`) - cấm trộn hai lớp vào cùng một tệp |

### 3.7 Ba Hồ Sơ Quy Mô và Bảng Tra Cứu Sự Cố 77 Nhánh

Phần này loại bỏ gánh nặng áp dụng máy móc cho nhóm nhỏ (`Solo / Nhóm 15`) và tăng tốc định vị sự cố trên `77` nhánh L2 (`35` Dimension + `22` Discipline + `20` Pillar).

- **Hồ sơ 1 Cá nhân Solo `1` người:** Bật `ON` cho `D1.1, D1.2, D1.3, D2.1, D2.2, D3.1, D4.1, D6.4, D6.5, D7.2, D7.3` và `DC2`; chạy `LIGHT` cho `D1C.1-D1C.2, D3C.1, D4C.2` (giữ `< 12` công cụ và `< 32K` ngữ cảnh trên `1` tác nhân); `SKIP` toàn bộ `D5.4, D8.4, D5C.3` và toàn bộ `P1..P5` cho tới khi cần chia việc cho người thứ hai.
- **Hồ sơ 2 Nhóm nhỏ `2-15` nhân sự (`12` dự án / `5` chi nhánh):** Bật đủ `D1..D8` (với `D8` giữ ở mức theo dõi dấu vết `D8.1-D8.2`), `DC1..DC4` mức vừa phải và chỉ bật `P1.1-P1.3`, `P2.2`, `P3.1`, `P4.1` tối giản; chưa ép đủ `4` chủ sở hữu `RACI` riêng biệt hay `WORM 7 năm` trừ khi thuộc ngành kiểm toán bắt buộc.
- **Hồ sơ 3 Doanh nghiệp Đa Phòng Ban `> 15` nhân sự:** Bật đầy đủ toàn bộ `8 Dimensions`, `5 Disciplines`, `5 Pillars` gồm `SPIFFE/OCAP`, `VPC-SC`, `WORM 7 năm`, `RACI 4 Chủ sở hữu`, `GitOps Dual BOM` và `EvalOps 100/5/1`.
- **Sổ Cắt tỉa Tháo cùm trên 84 Bài Cổng Web:** Kế thừa kiểm toán `81` lá V4.0 và cập nhật theo cấu trúc `84` bài cổng web V4.4: giữ nguyên `18` lá bất biến thuộc `3` rào cấm tháo (`11` rào ghi/dữ liệu, `5` rào duyệt phá hủy, `2` rào trần ngân sách), cắt bỏ `8` lá giàn giáo cũ (`khia-canh-2-khuon-mau-chuan`, `khia-canh-2-so-bay-loi-nghe`, `khia-canh-5-ho-so-ban-giao`, `khia-canh-6-phieu-dat-viec`, `khia-canh-6-bang-trang-thai-chung`, `an-toan-luat-dung-vong-tron`, `an-toan-cau-chi-doi-huong`, `bao-tri-nam-loi-tu-chu`; đã thăng cấp `khoi-diem-phu-luc-tu-khoa` lên `D1.3`) và gọt mỏng `10` lá cũ trong bộ `84` bài nguồn.

| Triệu chứng Sự cố Thực địa | Ngăn Gốc Bắt Buộc Soi Ngay | Cặp Hành Động Kỹ Thuật và Con Người |
| :--- | :--- | :--- |
| Phản hồi chậm, tốn nhiều lượt sửa hoặc cháy tiền API | `D5.5`, `D4.1`, `P3.1`, `DC4.2` | Bật `Adaptive Reasoning`, kiểm định `< 12` công cụ, kiểm tra bẫy `thinking-token` và cổng chặn tiền đa phương thức |
| Gửi nhầm dữ liệu thật, xóa nhầm hoặc bị tráo lệnh sau duyệt | `D6.4`, `D6.5`, `D7.4`, `DC3.2` | Kiểm tra `Signed Action Digest`, `Stage-Before-Act`, `0-Delete` và cổng duyệt nháp |
| Lọt tiêm lệnh gián tiếp từ email, tài liệu hay ảnh màn hình | `D2.1`, `D6.1`, `D6.2`, `P2.2` | Khóa thứ bậc `System > User > External`, tường lửa ngữ cảnh và lọc `ACL` trước khi xếp hạng |
| Đổi mô hình làm tụt chất lượng đột ngột nhưng nhật ký báo xanh | `D8.2`, `DC2.2`, `DC4.3`, `P4.4` | Kiểm tra ghim phiên bản `~6` tháng, dọn `stripSignatureBlocks`, chấm `Rogan-Gladen` và mẫu `up-but-wrong` |
| Hệ thống hay tự bịa nguồn hoặc trả lời sai khi thiếu thông tin | `D3.4`, `D6.2`, `D7.3`, `DC2.3` | Bắt buộc `Abstention`, mã tự gắn `Sources`, cấm hiện `%` tin cậy giả và soi `Vision Judge` |

## 4. CHECK Kiểm định Hình thức và Nhật ký Thử nghiệm

Các bằng chứng định lượng từ Z3 SMT và Lean 4 thuần đã khóa `15` cặp đơn chủ sở hữu (`G01..G15`, gồm `G15` tách Tư duy nghề `D3.2` khỏi Sổ tay vận hành công cụ `D4.1`) và `3` hồ sơ quy mô (bộ chứng minh V4.4 đặt tại `07_Verification/formal/`).

- **Kết quả Z3 V4.5 (`verify_framework_mece_z3_v44.py`):** Phiên bản Z3 `5.5.0`, `axioms_status: SAT`, `overall_status: "SAT & PROVED"` qua `9` nhóm kiểm chứng; kiểm tra chiều V4.5 `k=7` (`strict_split_telemetry=False`) trả `UNSAT` và `k=8` trả `SAT` (`k=8` strict trả `UNSAT` / `k=9` strict trả `SAT`); máy trạng thái `Separation of Duties` trả `SAT`, chứng minh `d8_self_grading_blocked: PROVED` và `author_eq_evaluator_blocked: PROVED`; cấu trúc `4x20` (`3-3-8-6`) trả `SAT` với `axis_3_label: "Ax3_TuChuVaRangBuoc"`, `homogeneity_proved: PROVED` và `legacy_ax3_rejected: PROVED`; phân hoạch `87/87` slug thật đạt `D1 = 2`, `D5 = 14`, `D6 = 6`, `Benchmark = 6` (`B_Compare = 3`, `B_CaseStudy = 3`), `unmapped_in_real: []`, `stale_in_map: []`; kiểm định `15` cặp giao thoa `G01..G15` đạt `single_owner_proved: PROVED`; kiểm tra đóng kín `SKILL OS` đạt `279` nút (`702` cạnh), `8` `DIMENSION_L1`, `77` `BLOCK_L2`, `has_legacy_asp0: false` và `human_review_gate_proved: PROVED`.
- **Kết quả Lean 4 V4.4 (`FrameworkMECEProofV44.lean`):** Chạy lệnh `verify` và `audit-axioms` đều đạt `PASS`, `15/15` định lý chứng minh thành công (`clean_standard_only: true`), `sorry_count: 0`, `admit_count: 0`, `forbidden_axioms_used: []`, `custom_axioms_used: []`, `all_axioms_used: ["propext"]`; các định lý quy nạp và phản ví dụ gồm `dim7_forces_security_ux_collision`, `dim8_separates_model_prompting_from_context`, `reachable_preserves_eval_gate`, `d8_cannot_self_grade_to_deployed`, `domain_craft_separated_from_app_manual`, `reachable_atom_preserves_human_gate`, và `scale_team_included_in_enterprise`.

## 5. CHECK Đối chiếu Vi mô 6 Nhánh và Kiểm chứng Hậu Vá V4.1

Tổng hợp đầy đủ kết quả đối chiếu độc lập của 6 Micro-Auditor cùng 4 Đường đua `/swarm` đã được nhập đầy đủ vào bản đặc tả V4.1.

| Nhánh Kiểm toán | Nguồn Đối chiếu Chính | Mức Khớp Khung Lõi | Điểm Bổ sung Trọng yếu Đã Nhập V4.1 | Quyết định Khóa Ranh giới MECE |
| :--- | :--- | :--- | :--- | :--- |
| Nhánh 1 Principles, D1, D2, D3 | Anthropic Memory/Dreaming/Unhobbling + O'Reilly `#05, #14, #22, #84, #148` | Khớp mạnh trên khung, bổ sung 14 lá L3 + V4.1 | Độc lập Nền tảng ở P02, Thứ bậc lệnh 90/10, DWPC KG, `dspy.RLM`, `Self-Notes`, `Single-Lever Sampling`, Abstention | `D2.1` giữ bất biến toàn cục, `D3.2` giữ SOP nạp trễ và biên dịch kỹ năng, `D3.3` sửa schema 1 lần, `D2.4` giữ tiền tố khác `P3.2` serving |
| Nhánh 2 D4, D5 Điều phối | Anthropic Async/ToolSearch/Always-On + O'Reilly `#03, #20, #29, #83, #102` | Khớp cấu trúc 3 tầng, vá V4.1 toàn diện | Hợp đồng 4 phần, định tuyến công cụ top-k, hộp cát GUI, điều phối `4.4x` vs `17.2x`, `Adaptive Reasoning` và cổng tiền đa phương thức | `D5.2` sở hữu `Outbox`, `D5.3` tách pha thu thập, `D5.5` giữ ngân sách vòng lặp, `D4.3` chờ trong phiên |
| Nhánh 3 D6, D7 UX | Anthropic Proxy/Classifier/Deferred + O'Reilly `#06, #19, #30, #71, #113` | Khớp lõi D6/D7, vá lỗ hổng thị giác và fallback | `D6.6` Cầu chì DoW/Kill-Switch 0-4, lọc LLM02, tiêm lệnh thị giác GUI, `Signed Action Digest`, `Resilient Core`, cấm Bollinger động SLA | `D6` khóa bằng mã thực thi, `D7` vẽ giao diện điều khiển, `P1.3` sở hữu `Case File` doanh nghiệp |
| Nhánh 4 D8, DC4, DC5 | Anthropic Unhobbling/FDE + O'Reilly `#05, #07, #08, #14, #22, #71` | Khớp tách D8 khỏi DC2, vá Bandits, Flex, SLERP | `Evidence Envelope`, `Bayesian Bandits`, `DiscoverSkill`, tiến hóa cấu trúc `Flex`, `SLERP/TIES/DARE`, ngưỡng `12/32K` và sàn `40K` token | `D8` chỉ thu thập và đề xuất qua `DC2`; `DC4.2` giữ quyền nới cổ chai HITL |
| Nhánh 5 DC1, DC2, DC3 | Anthropic FDE 5-Phase + O'Reilly `#08, #11, #12, #23, #30, #113` | Khớp cấu trúc, vá Rubric 8 bước, Vision Judge, 13-gram | `5-Red-Flag`, `Dimension-First 8-Step`, thiên lệch giám khảo, `Vision Judge`, chấm quỹ đạo `0.3`, quét `13-gram`, `Clawsona` | `DC2` sở hữu trọn cổng eval, `LLM-as-Jury` và bản đồ nhiệt lỗi; `DC3` ký chính sách và diễn tập người |
| Nhánh 6 Khóa 2 P1..P5 | Anthropic Managed vs Custom + O'Reilly `#04, #16, #82, #90, #95, #96, #104` | 20/20 lá được xác nhận, vá V4.1 định tuyến giá & 3-Wire | Chống Single-Pane, 3 Báu vật SHA-256, định tuyến `75x-125x`, `thinking-token`, `stripSignatureBlocks`, `3-Wire WebRTC/Bus`, `DORA Paradox` | `3` Hồ sơ quy mô (`Solo/Nhóm 15/Doanh nghiệp`) cắt bỏ tải nặng không cần thiết ở nhóm nhỏ |
