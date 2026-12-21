# Danh mục cấu trúc toàn bộ hệ thống lý thuyết xây dựng hệ thống AI (`4x20 | 8-5-5` V4.5)

Tài liệu này là tài liệu tham chiếu số 1 cho kỹ năng tư vấn thiết kế hệ thống AI. Mọi mục bên dưới đều đối chiếu trực tiếp từ [bản chốt 4 nhóm – 20 lời khuyên](06_PRINCIPLES_4_GROUPS_20_GUIDELINES_FINAL.md), [đặc tả gốc](SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md) và [quy trình thiết kế 6 giai đoạn](03_UNIFIED_AGENT_DESIGN_PROCESS_6_PHASES.md).

## Tổng quan cấu trúc toàn hệ thống

Hệ thống lý thuyết này gồm 5 phần tách riêng theo vai trò sử dụng. Mỗi phần trả lời một câu hỏi rõ ràng cho người quản lý.

- Phần 1 gồm **4 nhóm nguyên lý — 20 lời khuyên cụ thể** (`3 – 3 – 8 – 6`, trong đó Nhóm 3 giữ mã `Ax3` là **Tự chủ và Ràng buộc**).
- Phần 2 gồm 8 chiều thành phần kỹ thuật lắp vào hệ thống AI với tổng cộng 37 khối chức năng.
- Phần 3 gồm 5 nhóm kỷ luật hành động bắt buộc của con người với tổng cộng 22 hoạt động.
- Phần 4 gồm 5 nhóm hạ tầng vận hành ở quy mô doanh nghiệp với tổng cộng 20 khối chức năng.
- Phần 5 gồm mô hình bóc tách công việc 8 yếu tố và quy trình triển khai gồm 6 giai đoạn.

## Lý do và nguyên tắc sử dụng tài liệu gốc này

Nếu gộp việc của máy, việc của người và hạ tầng công ty vào một chỗ, người mới rất dễ lắp sai. Bạn có thể lắp thiếu bước kiểm tra hoặc lắp thừa hạ tầng đắt đỏ cho nhu cầu cá nhân. Tài liệu này tách rạch ròi ba lớp đó. Bạn dùng đến đâu thì mở đúng phần đó. Mọi khái niệm đều diễn đạt bằng lời văn đời thường. Các con số cấu trúc (4 nhóm nguyên lý – 20 lời khuyên cụ thể, 37 khối kỹ thuật, 22 hoạt động con người, 20 khối doanh nghiệp, 8 yếu tố và 6 giai đoạn) khớp đủ với 79 khối chức năng trong đặc tả gốc.

---

## Phần 1 - 4 nhóm nguyên lý — 20 lời khuyên cụ thể (`3 – 3 – 8 – 6`)

> Tính chất: Đây là 4 nhóm nguyên lý định hướng tùy chọn (*optional guidelines*), giúp người thiết kế tự soi chiếu bài toán thay vì quy tắc ép buộc cứng nhắc.

### Nhóm 1 (`Ax1`): Chọn đúng việc cho AI — *Việc này có nên giao cho AI không?*

- **`P01` Màng lọc hiệu quả kinh tế:** AI tốn chi phí thiết kế, xây dựng, đào tạo và duy trì, nên không phải việc nào giao cho AI cũng có lời.
- **`P02` Màng lọc năng lực và phân vai:** Không phải việc nào AI cũng làm tốt; cần phân vai trò phù hợp cho phần mềm, mã truyền thống hoặc con người.
- **`P03` Màng lọc mức độ tường minh của nghiệp vụ:** Việc gì chính con người còn chưa biết cách làm thì AI cũng khó có thể làm được.

### Nhóm 2 (`Ax2`): Xây kiến trúc Gọn và Bền — *Xây dựng AI sao cho nhẹ mà dùng được lâu, dễ bảo trì và nâng cấp?*

- **`P04` Tách khối độc lập:** Chia nhỏ hệ thống thành các khối cấu trúc độc lập để dễ nâng cấp khi một thành phần thay đổi (nghiệp vụ, đầu ra, mô hình...).
- **`P05` Nạp vừa đủ (Lean):** Chỉ nạp vừa đủ những gì AI cần để hoàn thành công việc (vừa đủ ngữ cảnh, vừa đủ khối chức năng), không thừa không thiếu; nếu AI đã làm tốt và ổn định thì không lắp thêm thành phần mới.
- **`P06` Gỡ bỏ phần thừa khi mô hình thông minh lên:** Khi mô hình ngày càng thông minh, các hướng dẫn, rào chắn hoặc bước trung gian từng dùng cho mô hình cũ có thể trở thành thừa thãi và là gánh nặng, cần chủ động gỡ bỏ.

### Nhóm 3 (`Ax3`): Tự chủ và Ràng buộc — *Làm sao để AI tự làm việc nhưng ít sai hơn, hậu quả nhỏ hơn và dễ khắc phục khi có sự cố?*

- **`P07` Cung cấp đầy đủ thông tin và cơ chế tự kiểm tra:** Giống như bất kỳ nhân sự nào, hãy cung cấp cho AI đủ bối cảnh và tài liệu cần thiết để hoàn thành việc; quan trọng hơn, hãy thiết kế thêm cơ chế tự kiểm tra (như bảng tiêu chí đánh giá, mẫu tham chiếu hoặc công cụ rà soát) để AI tự biết mình làm đúng hay sai trước khi trả kết quả.
- **`P08` Đặt giới hạn rõ ràng cho phạm vi hành động:** Hãy thiết kế các rào chắn và giới hạn quyền hạn để AI không thể tự khuếch đại lỗi sai; việc gỡ bỏ hoàn toàn rào chắn dễ đẩy người dùng vào những rủi ro khó đo đếm.
- **`P09` Cảnh giác với dữ liệu từ bên ngoài:** Khi đọc email, trang web hay tài liệu lạ, AI có thể bị cài cắm câu chữ vô tình hoặc cố ý dẫn đi chệch nhiệm vụ hoặc làm lộ thông tin; nguyên lý này khuyến nghị không mặc định xem dữ liệu từ bên ngoài là lệnh điều khiển đáng tin cậy.
- **`P10` Chấp nhận AI có thể sai và lỗi có thể tích lũy:** Nội dung nguyên lý này là nhận thức rõ AI không đúng trăm phần trăm và có thể mắc lỗi ở một thời điểm nào đó; qua nhiều bước chạy nối tiếp, sai lệch nhỏ ban đầu có thể khuếch đại thành hậu quả lớn (*sai một ly, đi một dặm*), nên cần chủ động dự phòng từ trước.
- **`P11` AI không chịu trách nhiệm, con người thì có:** AI có thể nhận lỗi và hỗ trợ sửa sai, nhưng người gánh chịu hậu quả cuối cùng về pháp lý, tài chính và uy tín rốt cuộc vẫn là con người.
- **`P12` Sao lưu dữ liệu theo chuẩn 3-2-1:** Nguyên lý này gợi ý duy trì 3 bản sao dữ liệu (1 bản đang dùng và 2 bản dự phòng), lưu trên 2 loại phương tiện khác nhau và giữ ít nhất 1 bản tách biệt vật lý (như lưu trữ đám mây hoặc ổ cứng đặt nơi khác) để có sẵn đường lui khi mất hoặc hỏng dữ liệu.
- **`P13` Lưu vết lịch sử và minh bạch quá trình làm việc:** Hãy thiết kế để AI ghi chép lại lịch sử thao tác, nêu rõ lý do đằng sau từng quyết định và sao lưu trước các bước thay đổi lớn, giúp con người dễ lần ngược nguyên nhân và khôi phục trạng thái cũ.
- **`P14` Dừng chân trước các quyết định quan trọng:** Trước các thao tác khó hoặc không thể rút lại (đăng bài công khai, xóa tệp, thanh toán dịch vụ, gửi tài liệu cho khách hàng), hãy thiết kế để AI dừng lại chờ con người trực tiếp đọc, kiểm tra và đưa ra quyết định.

### Nhóm 4 (`Ax4`): Nâng cấp và Huấn luyện — *Làm sao để cải thiện chất lượng của AI qua thời gian?*

- **`P15` Chia nhỏ khi làm sai rồi mở rộng từng bước:** Khi AI làm chưa đạt, nguyên nhân thường do đầu việc quá lớn hoặc hướng dẫn chưa đủ rõ. Nguyên lý này gợi ý chia nhỏ bài toán để giảm độ khó, làm chắc từng phần nhỏ rồi mới mở rộng dần phạm vi.
- **`P16` Làm tốt từng phần nền tảng trước khi thêm phần mới:** Hãy tập trung cải thiện rõ rệt một yếu tố tại một thời điểm (như bổ sung ngữ cảnh đầy đủ, viết lại câu lệnh rõ nghĩa hơn hoặc đổi sang mô hình phù hợp hơn) thay vì lắp thêm hàng loạt thành phần nâng cao cùng lúc, giúp bạn đo được đúng tác động của từng thay đổi.
- **`P17` Chất lượng hơn số lượng:** Việc đưa vào hàng nghìn trang tài liệu hay hàng trăm mẫu thử thường kém hiệu quả hơn so với một bộ dữ liệu mẫu sạch, chất lượng cao cùng những bản hướng dẫn cô đọng.
- **`P18` Phân vai và chuyên môn hóa khi mở rộng:** Khi cần nâng cấp thêm năng lực mới, hãy tách thành các kỹ năng hoặc trợ lý chuyên biệt có điều hướng theo tình huống thay vì nhồi thêm vào một con duy nhất; việc gom tất cả vào một chỗ có thể tiện lúc đầu nhưng dễ làm phình bộ nhớ, khiến hệ thống cồng kềnh và khó bảo trì.
- **`P19` Tích lũy kho dữ liệu kiểm chứng:** Hãy thiết kế thói quen lưu lại các lỗi sai kèm bản sửa đã kiểm chứng để làm bộ đề kiểm thử cho những lần nâng cấp sau; cho kỹ năng hoặc trợ lý chạy lại trên bộ đề này giúp phát hiện lỗi lặp lại và cho phép AI tự kiểm tra đối chiếu thay con người.
- **`P20` Tránh vá tủ (Overfitting) và khái quát hóa cải tiến:** Việc viết chỉ dẫn riêng lẻ cho từng tình huống nhỏ sẽ nhanh chóng làm phình kho hướng dẫn. Nguyên lý này khuyến nghị chỉ ghi luật riêng cho các lỗi đặc trưng, phổ biến nhất; còn lại nên tìm quy luật chung để khái quát hóa cho tinh gọn, hoặc dùng mã lập trình xử lý dứt điểm thay vì nhồi thêm vào câu lệnh.

---

## Phần 2 - Tám chiều thành phần kỹ thuật lắp vào hệ thống AI

Phần này mô tả 37 khối mảnh ghép kỹ thuật gắn trực tiếp vào phần mềm trợ lý.

### D1. Models ↔ Reasoning · Chọn mô hình, giao đề bài và chỉnh độ sâu suy luận

- **D1.1 · Model Config `[Cấu hình]`:** Bảng phân công loại mô hình phù hợp với từng độ khó công việc. Việc lọc dữ liệu thô dùng mô hình nhẹ cho nhanh và rẻ, còn việc lập luận khó mới gọi mô hình mạnh.
- **D1.2 · System Prompt `[Câu lệnh gốc]`:** Bản mô tả công việc gốc nạp riêng cho từng trợ lý. Tài liệu này quy định vai trò, mục tiêu, bố cục mong muốn và nguyên tắc phản biện thẳng thắn khi người hỏi nêu ý sai.
- **D1.3 · Reasoning Config `[Cấu hình]`:** Bảng chỉnh cách suy nghĩ của mô hình cho từng lượt gọi. Nó chỉnh độ sâu suy luận cùng độ chặt chẽ hay bay bổng khi chọn từ (qua tham số `temperature` hoặc `top_p`), đồng thời tránh nhồi mẹo suy luận thừa vào mô hình vốn tự suy nghĩ tốt.

### D2. Context ↔ Memory · Luật nền, bản đồ kho, kéo tri thức, lưu và nén trí nhớ

- **D2.1 · Rules Files `[Tệp Luật]`:** Các tệp quy tắc thường trực đặt ở gốc dự án như `AGENTS.md`, `CLAUDE.md` và thư mục `rules`. Tệp này xếp thứ bậc rõ ràng: lệnh hệ thống đứng trên lệnh người dùng, còn dữ liệu từ ngoài gửi vào xếp dưới cùng.
- **D2.2 · Context Map & Namespaces `[Tệp Mục lục & Phân vùng]`:** Bản đồ chỉ đường như `INDEX.md` hay `codemap.md` giúp AI tìm đúng tài liệu thay vì đọc mò cả thư mục. Khối này cũng tách vùng tài liệu chính thức khỏi vùng nháp và phân loại dữ liệu theo mức độ tin cậy.
- **D2.3 · Retrieval Engine `[Mã nguồn & Kho chỉ mục]`:** Bộ máy tìm kiếm kết hợp tìm theo từ khóa, tìm theo nghĩa và tra cứu bảng dữ liệu. Khi kho tài liệu phình to hàng nghìn trang, bộ máy này chỉ kéo đúng vài đoạn liên quan vào cho AI đọc.
- **D2.4 · Memory & Cache Store `[Kho dữ liệu & Mã nguồn]`:** Kho lưu trí nhớ dài hạn qua nhiều buổi làm việc như `MEMORY.md` hoặc cơ sở dữ liệu phiên. Kho này tách hướng dẫn khỏi tiến độ việc, đồng thời giữ cố định phần đầu câu lệnh (bộ nhớ đệm `KV-Cache`) để AI không mất công đọc lại từ đầu.
- **D2.5 · Multimodal Ingestion & Normalization Pipeline `[Mã nguồn & Đường ống Tiền xử lý]`:** Đường ống chuẩn hóa tệp đầu vào đa phương tiện trước khi lập chỉ mục ở `D2.3` (luật `G16`). Khối này kiểm tra chất lượng ảnh hoặc PDF quét, bảo toàn bố cục bảng biểu, tách lời thoại âm thanh và chuẩn hóa định dạng số Việt Nam (`1.234,56 -> 1234.56`) kèm siêu dữ liệu nguồn.

### D3. Skills ↔ Expertise · Nhận diện nghề, cẩm nang, khuôn và bằng chứng đầu ra

- **D3.1 · Skill Manifest `[Câu lệnh / Khai báo Chuẩn]`:** Phần nhãn giới thiệu ngắn ở đầu mỗi tệp kỹ năng. Nhãn này ghi rõ điều kiện kích hoạt để hệ thống gọi đúng chuyên môn, tránh nhầm lẫn hoặc bỏ sót.
- **D3.2 · Skill Playbooks `[Tệp Tài liệu / Hướng dẫn]`:** Quyển cẩm nang hướng dẫn nghiệp vụ nằm trong tệp `SKILL.md` và thư mục tài liệu đi kèm. Trợ lý chỉ mở cẩm nang này ra đọc khi nhận đúng nhiệm vụ tương ứng.
- **D3.3 · Output Schemas `[Cấu hình / Mã nguồn]`:** Bộ khuôn mẫu quy định chặt cấu trúc dữ liệu trả về (chẳng hạn chuẩn `JSON Schema` gồm đủ cột và kiểu dữ liệu). Hệ thống tách bước suy nghĩ khỏi bước điền dữ liệu vào khuôn và giới hạn số lần tự sửa lỗi định dạng.
- **D3.4 · Evidence Guard `[Mã nguồn tùy chọn]`:** Bộ kiểm tra buộc trợ lý gắn nguồn trích dẫn hoặc bằng chứng làm việc thật (như tệp đã ghi, kết quả thử nghiệm hoặc biên nhận công cụ). Khi thiếu bằng chứng xác thực, bộ kiểm tra buộc AI báo cáo trung thực thay vì đoán mò.

### D4. Tools ↔ Action · Đặc tả và sổ tay, cửa ngõ, hàng đợi ngầm và hộp cát

- **D4.1 · Tool Specs & Manuals `[Khai báo & Sổ tay Dòng lệnh]`:** Phần định nghĩa tham số công cụ cùng sổ tay thao tác qua cửa sổ dòng lệnh (`CLI`). Phần hướng dẫn công cụ dùng chung này được tách bạch khỏi cẩm nang nghiệp vụ ở `D3.2` theo luật `G15`.
- **D4.2 · Tool Gateway `[Mã nguồn]`:** Lớp cổng giúp AI gọi phần mềm ngoài qua chuẩn giao tiếp chung (`MCP`), trình bao dòng lệnh hoặc công cụ tìm kiếm theo nhu cầu (`ToolSearch`). Lớp này kiểm tra an toàn đầu vào, tách lệnh đọc khỏi lệnh ghi, xử lý lỗi trật tự và rút ngắn dữ liệu trả về chống tràn bộ nhớ.
- **D4.3 · Async Task Queue `[Mã nguồn & Hàng đợi]`:** Hàng đợi xử lý ngầm dành cho những công cụ chạy mất nhiều phút hoặc nhiều giờ. Nó cấp mã theo dõi, báo tiến độ định kỳ và cho phép người dùng bấm hủy an toàn giữa chừng.
- **D4.4 · Execution Sandbox `[Hạ tầng / Container]`:** Phòng thí nghiệm khép kín giúp AI chạy thử mã nguồn, xử lý tệp hàng loạt hoặc bấm thử giao diện web. Nhờ được cách ly hoàn toàn, mọi sai sót khi chạy thử không làm hỏng máy thật.

### D5. Orchestration ↔ Autonomy · Luồng cứng, chạy ngầm, tự chủ, nhiều trợ lý và dừng vòng lặp

- **D5.1 · Workflow Pipelines `[Mã nguồn]`:** Dây chuyền lắp ráp cố định viết sẵn bằng mã cho quy trình đã rõ từng bước. Cách này chạy ổn định và rẻ hơn nhiều so với việc để AI tự nghĩ đường đi mỗi lượt.
- **D5.2 · Daemon & Scheduler `[Tiến trình nền & Kho sự kiện]`:** Bộ máy trực chạy ngầm liên tục, gồm đồng hồ hẹn giờ định kỳ và hộp thư nhận sự kiện chống trùng lặp. Nó cũng giữ hàng đợi điều tiết tin nhắn gửi ra ngoài (chủ quản theo luật `G01`).
- **D5.3 · Agent Loop `[Mã nguồn]`:** Vòng lặp điều khiển lõi cho phép một trợ lý AI tự làm nhiều bước đến khi xong việc. Vòng lặp tách rõ pha đi thu thập thông tin khỏi pha dừng lại tổng hợp báo cáo.
- **D5.4 · Subagent Orchestrator `[Mã nguồn & Cấu hình]`:** Bộ điều phối khi nhiều trợ lý cùng chia việc. Mỗi trợ lý con nhận phiếu bàn giao rõ ràng, chịu giới hạn độ sâu ủy quyền và chạy trên thư mục tách riêng (`worktree`) để không ghi đè bài của nhau.
- **D5.5 · Loop & Step Limits `[Mã nguồn & Cấu hình]`:** Bộ đếm giới hạn số bước và số lần thử lại trong một phiên. Nếu phát hiện trợ lý lặp quẩn cùng một lỗi hoặc đứng yên quá lâu, bộ đếm này lập tức cắt vòng lặp an toàn.

### D6. Guardrails ↔ Safety · Danh tính, đầu vào, lúc chạy, đầu ra, hoàn tác và ngắt khẩn

- **D6.1 · Context Firewall `[Mã nguồn / Lớp trung gian]`:** Lớp màng lọc kiểm tra văn bản và hình ảnh từ ngoài gửi vào. Nó gắn nhãn nguồn chưa tin cậy, chặn câu lệnh ngầm gài bẫy và lọc quyền trước khi AI đọc trí nhớ chung.
- **D6.2 · Output & Secret Filter `[Mã nguồn / Lớp trung gian]`:** Bộ lọc quét sạch mật khẩu hoặc thông tin nhạy cảm trước khi câu trả lời hiện ra màn hình. Nó cũng làm sạch dữ liệu đầu ra để ngăn mã độc chèn vào trình duyệt hay cơ sở dữ liệu.
- **D6.3 · Agent Identity & RBAC `[Cấu hình & Phân quyền]`:** Thẻ định danh riêng và bảng phân quyền tối thiểu theo vai trò (`RBAC`) cho từng trợ lý lúc chạy. Phần thẩm định nhà cung cấp và rà lỗ hổng trước khi cài đặt thuộc kỷ luật quản trị rủi ro của con người (`D3C.4`), còn khâu kiểm tra tự động danh mục thành phần trên đường ống phát hành thuộc trụ cột kỹ thuật nền tảng doanh nghiệp (`P4.3`).
- **D6.4 · Policy Hooks & Secret Proxy `[Tệp Luật & Dịch vụ trung gian]`:** Chốt chặn kiểm tra quy định quyền hạn và mã xác nhận chống tráo lệnh ngay trước khi công cụ chạy. Một dịch vụ trung gian sẽ tự điền mật khẩu ở tầng dưới để trợ lý AI không bao giờ thấy mật khẩu thật.
- **D6.5 · Rollback Ledger & Quarantine `[Kho dữ liệu & Thư mục]`:** Lưới bảo hiểm cho mọi thao tác thay đổi dữ liệu. Hệ thống chạy thử mô phỏng trước khi làm thật, ghi sổ hoàn tác, khóa lệnh trùng và đưa tệp cũ vào khu cách ly thay vì xóa mất.
- **D6.6 · Kill Switch & Cost Caps `[Cấu hình & Mã nguồn]`:** Cầu dao tổng bảo vệ an toàn và ngân sách. Nó gồm công tắc ngắt khẩn nhiều cấp, giới hạn tốc độ gọi mỗi phút và mức trần chi tiêu tối đa.

### D7. Interface ↔ Collaboration · Khởi phát, lái kế hoạch, tự chủ, duyệt và tiến độ

- **D7.1 · Command & Trigger UI `[Giao diện]`:** Các nút bấm, menu hoặc câu lệnh gõ nhanh ngay trong không gian làm việc. Người dùng chỉ cần một chạm hoặc gõ từ khóa ngắn để khởi động quy trình trên Web, Chat hay cửa sổ dòng lệnh.
- **D7.2 · Plan & Steering UI `[Giao diện]`:** Khung hiển thị trước bảng kế hoạch từng bước trước khi máy làm việc lớn. Bạn có thể bấm chạy, tạm dừng, chỉnh hướng giữa chừng hoặc quay lại một nhánh mà không mất công sức cũ.
- **D7.3 · Autonomy & Preview UI `[Giao diện]`:** Bộ chỉnh mức độ tự chủ cho trợ lý, từ chỉ viết nháp chờ duyệt đến tự chạy hoàn toàn. Màn hình cũng hiện sẵn ước tính chi phí cùng nguồn trích dẫn để bạn dễ kiểm tra.
- **D7.4 · Approval Cards `[Giao diện]`:** Thẻ xác nhận cho các thao tác rủi ro như gửi thư hay sửa dữ liệu, dùng chung trên Web, Zalo và Teams. Thẻ có nút duyệt, sửa hoặc từ chối, đồng thời gom nhóm các mục giống nhau để người duyệt đỡ mỏi mắt.
- **D7.5 · Progress & Resume UI `[Giao diện]`:** Thanh báo tiến độ chi tiết kèm từng phần kết quả cho các tác vụ chạy lâu. Nếu mất kết nối giữa chừng, bạn có thể bấm nút tiếp tục ngay từ điểm đã lưu gần nhất.
- **D7.6 · Full-Duplex Voice & Barge-In UI `[Giao diện]`:** Giao diện thoại hai chiều thời gian thực quản lý luân phiên lời nói, ngắt lời sớm và tách kênh phản hồi khỏi tác vụ nền (luật `G17`). Khi người dùng nói chen, khối này dừng ngay luồng phát âm thanh và gửi tín hiệu hủy sang hàng đợi `D4.3`.

### D8. Observability ↔ Learning · Ghi vết, đo trôi, học định tính và tối ưu định lượng

- **D8.1 · Trace & Audit Logs `[Kho dữ liệu / Nhật ký]`:** Hộp đen lưu toàn bộ lịch sử hoạt động của trợ lý từ lúc nhận việc đến lúc trả kết quả. Mọi thông tin cá nhân đều được che mờ trước khi lưu để phục vụ kiểm toán khi phát sinh lỗi ngầm.
- **D8.2 · Telemetry & Drift Monitor `[Mã nguồn & Bảng đo]`:** Bảng đo các tín hiệu vận hành như tần suất người dùng phải nhắc lại hoặc tỷ lệ báo lỗi tăng cao. Nhờ đó, đội ngũ phát hiện sớm khi chất lượng trả lời của AI bị trượt dốc.
- **D8.3 · Lesson & Skill Miner `[Kho dữ liệu & Kịch bản]`:** Hệ thống gom các ca lỗi lặp lại thành bản nháp bài học kinh nghiệm hoặc đề xuất kỹ năng mới. Mọi bản nháp đều phải gửi về kho chuyên môn để con người thẩm định trước khi áp dụng.
- **D8.4 · Auto-Tuning Pipeline `[Mã nguồn / Dây chuyền]`:** Dây chuyền thử nghiệm chạy ngoại tuyến định kỳ bằng công cụ tự động tối ưu câu lệnh (như `DSPy` hay `GEPA`). Nó dùng dữ liệu thật và bộ chấm điểm để tìm cấu hình tốt hơn rồi xuất bản nháp chờ duyệt độc lập.

---

## Phần 3 - Năm nhóm kỷ luật hành động của con người

Máy móc thông minh đến đâu cũng cần kỷ luật vận hành của con người. Đây là 22 hoạt động đội ngũ phải tự làm.

### DC1. Discovery & Validation · Khám phá bài toán, lọc Không-AI và kiểm chứng mẫu

- **D1C.0 · User Research & Storyboarding `[Khảo sát & Kịch bản lỗi]`:** Người quản lý và kỹ sư ngồi quan sát trực tiếp cách nhân viên làm việc hằng ngày. Cả nhóm rà soát 5 dấu hiệu rủi ro khả thi và vẽ trước kịch bản lỗi trước khi viết đặc tả.
- **D1C.1 · Non-AI Screening `[Quy tắc Sàng lọc]`:** Kiểm tra 5 điều kiện loại trừ trước khi quyết định dựng AI. Bất kỳ khâu nào giải trọn vẹn bằng tra bảng, công thức hoặc phần mềm thường đều phải loại khỏi phạm vi AI.
- **D1C.2 · Business Case & Kill Criteria `[Bài toán & Cam kết dừng]`:** Quy đổi giá trị thu được và thiệt hại khi sai cho từng tình huống. Dự toán chi phí vận hành gấp 10 đến 20 lần chi phí gọi thử một lượt (cộng thêm 30% nếu nhiều trợ lý cùng chạy) và ký trước ngưỡng dừng dự án.
- **D1C.3 · Requirements & Quality Bar `[Tài liệu Đặc tả]`:** Chốt thành văn bản mức chất lượng tối thiểu chấp nhận được (`MVQ`) cùng quy mô áp dụng (Solo, Team hay Enterprise). Bản đặc tả này làm hợp đồng nghiệm thu giữa người đặt hàng và đội kỹ thuật.
- **D1C.4 · Rapid Prototyping & Technical Spikes `[Thử nghiệm Mẫu]`:** Người thật đóng vai trợ lý thủ công kết hợp bản chạy thử nhỏ trên 9 đến 12 người dùng qua 3 đến 4 vòng. Cách này giúp kiểm chứng nhu cầu thật trước khi đầu tư xây hệ thống lớn.

### DC2. Testing & Evaluation · Giữ bộ đề chuẩn, hiệu chỉnh chấm, phân tích lỗi và kiểm thử mù

- **D2C.1 · Benchmark & QA Ownership `[Phân công Vai trò]`:** Giao quyền giữ kho đề thi kiểm tra cho nhóm độc lập hoàn toàn với đội xây dựng và nhánh tự tối ưu `D8`. Nhóm này nắm quyền quyết định cho phép phát hành.
- **D2C.2 · Rubric Design & Judge Calibration `[Bảng tiêu chí & Hiệu chỉnh]`:** Lập bảng tiêu chí chấm đúng hoặc sai gồm 8 bước rõ ràng. Kiểm tra độ khớp giữa máy chấm tự động và chuyên gia (đạt đồng thuận từ 0.6 trở lên) để loại bỏ thói quen máy chấm thiên vị câu trả lời dài.
- **D2C.3 · Failure Analysis & Visual QA `[Phân tích Lỗi & Soi giao diện]`:** Sửa mọi điểm mơ hồ trong bản đặc tả trước khi viết bài kiểm tra, rồi phân loại lỗi theo nhóm nguyên nhân. Với đầu ra là hình ảnh hoặc giao diện web, con người bắt buộc mở soi trực tiếp bằng mắt.
- **D2C.4 · Blind & Adversarial Testing `[Bộ đề Thử]`:** Chia bộ đề tự nhiên thành 60% phần tinh chỉnh và 40% giữ kín làm đề thi mù gồm cả câu hỏi bẫy. Bài thi chấm từng bước trung gian chứ không chỉ nhìn kết quả cuối.
- **D2C.5 · Clean-Room & Regression Verification `[Quy trình Nghiệm thu]`:** Chấm bài trong phiên phòng sạch tách khỏi lịch sử soạn thảo để chống học tủ. Chạy lại bộ đề cũ nhằm bảo đảm bản nâng cấp mới không làm tụt chất lượng phần đang chạy tốt.

### DC3. Risk Governance & Control · Phân loại dữ liệu, phân quyền, tấn công thử, thẩm định và sổ rủi ro

- **D3C.1 · Data Classification & Model Approval `[Bảng Phân loại]`:** Phân loại toàn bộ tài liệu công ty theo mức độ bảo mật từ công khai đến tuyệt mật. Lãnh đạo ký duyệt rõ nhà cung cấp mô hình nào được phép tiếp nhận từng cấp dữ liệu.
- **D3C.2 · RACI & Autonomy Boundaries `[Ma trận Phân quyền]`:** Lập bảng phân công bốn vai trò (`RACI`: người làm, người duyệt cuối, người tư vấn và người nhận thông tin). Dựa vào mức rủi ro và khả năng hoàn tác, bảng quy định rõ việc nào AI tự chạy hay phải xin duyệt.
- **D3C.3 · Threat Modeling & Red Teaming `[Hồ sơ Đe dọa & Tấn công thử]`:** Lập danh sách nguy cơ kẻ xấu lợi dụng ranh giới tin cậy để đánh cắp dữ liệu hoặc lừa AI. Tổ chức tấn công thử chủ động và rà xem người dùng có bị lệ thuộc quá mức vào trợ lý không.
- **D3C.4 · Supply-Chain Vetting & Kill-Switch Drills `[Bảng kiểm & Diễn tập]`:** Thẩm định nhà cung cấp, quét bảng kê thành phần phần mềm và lỗ hổng (`SBOM` và `SCA`) trước khi cài gói mới (tách khỏi phân quyền lúc chạy ở `D6.3` và đường ống tự động doanh nghiệp ở `P4.3`). Tổ chức diễn tập định kỳ 5 kịch bản bấm ngắt khẩn cấp để đội ngũ thao tác thuần thục.
- **D3C.5 · Risk Tracking & Post-Mortems `[Sổ Rủi ro & Hậu kiểm]`:** Duy trì sổ theo dõi rủi ro sống để bắt đúng lỗi "báo chạy xong nhưng kết quả sai" với tỷ lệ báo nhầm dưới 10%. Sau sự cố, cả nhóm họp tìm nguyên nhân gốc thay vì đổ lỗi cá nhân.

### DC4. Maintenance & Simplification · Dọn ngữ cảnh, cắt vá tạm, chống trôi và tổng kết bàn giao

- **D4C.1 · Context Hygiene & Memory Cleanup `[Đợt Dọn dẹp]`:** Định kỳ rà soát lại kho tài liệu để xóa chỉ dẫn lỗi thời hoặc mâu thuẫn nhau. Thanh lọc ký ức hết hiệu lực và kiểm tra kỹ khu cách ly nhiễm độc trước khi khôi phục.
- **D4C.2 · Workaround Pruning & Scope Review `[Đợt Rà soát Quý]`:** Mỗi quý một lần, cắt bỏ các mẹo vá tạm và công cụ thừa khi mô hình mới đã tự làm tốt. Giữ cho mỗi trợ lý tinh giản dưới 12 công cụ và dưới 32 nghìn đơn vị từ ngữ cảnh, bảo toàn 3 rào an toàn và chỉ nới quyền duyệt khi có số liệu chứng minh.
- **D4C.3 · Version Pinning & Drift Check `[Lịch Hiệu chỉnh]`:** Ghim cố định số phiên bản mô hình đang chạy ổn định để tránh đổi tính bất ngờ. Mỗi 6 tháng hoặc khi đổi hãng, chấm lại 10 đến 15 mẫu neo chuẩn và giữ nhịp thực hành để nhân sự không mất tay nghề.
- **D4C.4 · Retrospectives & Handover `[Sổ Bài học & Giao ca]`:** Tách hai luồng xử lý bài học: lỗi cá biệt sửa ngay tại chỗ, còn lỗi hệ thống lập đề xuất trình duyệt chung. Chuẩn hóa quy trình giao ca và bàn giao tri thức giữa các nhân sự.

### DC5. Knowledge Curation & Training · Quan sát chuyên gia, làm sạch dữ liệu mẫu và huấn luyện

- **D5C.1 · Expert Shadowing & Task Progression `[Quan sát & Phân bậc bài tập]`:** Ngồi quan sát chuyên gia giỏi trong 30 phút lúc thao tác thật để rút thành tài liệu rõ ràng. Sau đó sắp xếp hệ thống bài tập cho trợ lý từ dễ đến khó.
- **D5C.2 · Data Cleaning & Example Curation `[Quy trình Làm sạch]`:** Ưu tiên sửa lỗi bằng cách làm sạch tài liệu, nâng cấp tra cứu và tuyển chọn ví dụ chuẩn qua 4 bước trước khi chạm vào trọng số. Bổ sung ca sát biên và cấm dùng dữ liệu thô do AI tự đẻ ra để huấn luyện lại vì sẽ gây suy thoái mô hình.
- **D5C.3 · Fine-Tuning & Model Distillation `[Đợt Huấn luyện]`:** Chỉ ghép trọng số, áp dụng các kỹ thuật huấn luyện bổ sung và tinh chỉnh nhẹ mô hình khi dữ liệu đã sạch (`SFT`, `LoRA`, `DPO` hoặc `RLVR`) hay chưng cất kiến thức sang mô hình nhỏ sau khi bộ chấm điểm ở `D2C.2` đã hiệu chỉnh chuẩn và qua nghiệm thu ở `DC2`.

---

## Phần 4 - Năm nhóm hạ tầng mở rộng cho doanh nghiệp

Khi mở rộng cho nhiều phòng ban trên 15 người, doanh nghiệp cần thêm 5 lớp hạ tầng dùng chung gồm 20 khối chức năng này.

### P1. Enterprise Workspace & Approval Hub · Bảng điều hành, trạm duyệt, hồ sơ và đa kênh

- **P1.1 · Operations Dashboard & Shared Kanban `[Nền tảng Web]`:** Màn hình điều hành nghiệp vụ và bảng thẻ việc dùng chung giữa người với AI toàn công ty. Giao diện này thiết kế riêng cho nhân viên nghiệp vụ, tách hẳn khỏi màn hình kỹ thuật của lập trình viên.
- **P1.2 · Centralized Approval Queue `[Trạm Duyệt Tập trung]`:** Gom mọi yêu cầu nhạy cảm liên phòng ban về một hộp thư phê duyệt duy nhất. Trạm thực thi tự duyệt theo ngưỡng bằng chứng kế thừa từ `D4C.2` (luật `G10`) và phát cảnh báo chống quá tải người duyệt.
- **P1.3 · Shared Case Files & Pinboard `[Hồ sơ Vụ việc]`:** Lưu toàn bộ bối cảnh xử lý vụ việc liên phòng ban kèm bảng ghim bằng chứng gốc trên một hồ sơ chung (luật `G03`). Nhờ vậy, nhiều nhân sự và trợ lý tiếp nối việc liền mạch mà không phải hỏi lại từ đầu.
- **P1.4 · Omnichannel Enterprise Connectors `[Cầu nối Đa kênh]`:** Hợp nhất yêu cầu từ Slack, Teams, Email, phần mềm khách hàng và cuộc gọi thoại về cùng bộ điều phối trung tâm. Các kênh nối thẳng vào hàng đợi thông báo chung ở `D5.2` (luật `G01`) nên không nhân bản quy tắc.

### P2. Enterprise Data & Audit Backbone · Toàn vẹn dữ liệu, truy xuất phân quyền, trí nhớ 4 tầng và nhật ký bất biến

- **P2.1 · Data Integrity & Freshness SLAs `[Quy chuẩn & Đường ống Dữ liệu]`:** Kiểm tra dấu vân tay kỹ thuật cho 3 kho tài sản lõi (hướng dẫn, tri thức và lịch sử) để chống sửa đổi trái phép. Áp dụng 6 tiêu chuẩn sạch dữ liệu kèm lịch làm mới theo giờ, ngày hoặc tuần.
- **P2.2 · Access-Controlled RAG & Knowledge Graph `[Kho Tri thức & Đồ thị Tổ chức]`:** Kết hợp tìm kiếm thông minh với đồ thị tri thức toàn công ty, nhưng buộc lọc quyền truy cập theo vai trò và thuộc tính (`ACL` và `ABAC`) trước khi xếp hạng kết quả (luật `G02`). Cách này ngăn nhân viên phòng này đọc chéo tài liệu mật của phòng khác.
- **P2.3 · Tiered Memory & Near-Miss Bank `[Kho Trí nhớ Tổ chức]`:** Tách 4 tầng trí nhớ từ phiên làm việc, cá nhân, phòng ban tới toàn công ty. Thông tin cũ tự hết hạn đúng lúc, kèm một kho riêng lưu các ca suýt lỗi để cả tổ chức phòng ngừa.
- **P2.4 · Immutable Audit Logs & Crypto-Erasure `[Kho Nhật ký Pháp lý]`:** Lưu nhật ký quyết định trong kho chỉ ghi một lần không thể sửa xóa (`WORM`) suốt 7 năm phục vụ kiểm toán. Khi cần xóa dữ liệu cá nhân của khách, hệ thống hủy chìa khóa giải mã riêng để dữ liệu biến mất dưới 90 giây.

### P3. Inference Platform & AI FinOps · Cổng AI, cụm suy luận, thực thi bền vững và quản trị chi phí

- **P3.1 · Central AI Gateway & Agent Protocols `[Cổng Hạ tầng & Giao thức]`:** Trạm trung chuyển duy nhất cho mọi cuộc gọi AI, cho phép chuyển linh hoạt giữa gọi trực tiếp, qua cổng chung hay tự vận hành. Trạm phân bổ mô hình theo bậc giá, dọn dấu vết riêng khi đổi hãng và hỗ trợ chuẩn giao tiếp, thanh toán liên hệ thống (`A2A` và `AP2`).
- **P3.2 · Low-Latency Serving & Overload Protection `[Cụm Máy chủ Suy luận]`:** Tối ưu máy chủ để chữ đầu tiên hiện ra dưới 400 mili-giây, tách cụm đọc ngữ cảnh khỏi cụm viết chữ và tách kênh thoại khỏi kênh công cụ. Hệ thống kìm hãm bùng nổ yêu cầu song song chống tự làm sập cụm (luật `G05`).
- **P3.3 · Durable Execution & Model Hosting `[Hạ tầng Bền vững & Lưu mô hình]`:** Chạy quy trình dài ngày bền vững dù máy chủ phải khởi động lại giữa chừng. Hạ tầng hỗ trợ nhiều bộ tinh chỉnh nhẹ dùng chung một mô hình nền (`Multi-LoRA`) để tiết kiệm chi phí máy chủ khi triển khai mô hình nhỏ.
- **P3.4 · AI FinOps & Quota Management `[Hệ thống Quản trị Chi phí]`:** Đo lường chi phí sử dụng AI chi tiết đến từng phòng ban và từng quy trình nghiệp vụ. Bộ phận tài chính cấp hạn mức động và áp trần ngân sách nối tiếp từ cấp công ty xuống từng phòng ban và nhóm.

### P4. Platform Engineering & Day-2 Ops · Khuôn mẫu chuẩn, phát hành hai làn, danh mục kép và đánh giá liên tục

- **P4.1 · Golden Templates & Central Registry `[Bộ Mẫu Chuẩn & Kho Đăng ký]`:** Cung cấp sẵn bộ khuôn mẫu để dựng xong một trợ lý đạt chuẩn chỉ trong 30 phút. Toàn bộ trợ lý, kỹ năng và cổng công cụ phải ghi danh vào kho tập trung để chặn công cụ trôi nổi.
- **P4.2 · Atomic Packaging & Dual-Lane CI/CD `[Đường ống Phát hành]`:** Đóng gói đồng bộ toàn bộ thành phần trợ lý thành một gói phát hành duy nhất. Đường ống kiểm tra tách thành hai làn: làn nhanh cho sửa lỗi nhỏ và làn kiểm định kỹ khi đổi hành vi hoặc mô hình (luật `G13`).
- **P4.3 · GitOps Deployment & Dual BOM `[Cấu hình triển khai & Danh mục kép]`:** Quản trị cấu hình phát hành qua kho mã nguồn có lịch sử duyệt rõ ràng. Trước khi chạy thật, đường ống kỹ thuật tự động xuất và kiểm tra cả bảng kê thành phần phần mềm (`SBOM`) lẫn bảng kê thành phần mô hình (`ML-BOM`) theo luật `G13`, tách bạch khỏi bước chuyên gia thẩm định trước khi cài đặt ở `D3C.4`.
- **P4.4 · Telemetry & Continuous EvalOps `[Nền tảng Quan sát & Phát hành]`:** Chuẩn hóa đo đạc mở chung của ngành, gom cụm lỗi đã che danh tính và chạy chấm điểm liên tục theo tỷ lệ 100/5/1 (`EvalOps`, tức là theo dõi 100% chỉ số bề mặt, chấm tự động 5% mẫu và chuyên gia soi sâu 1%) dựa theo chuẩn từ `D2C.2` (luật `G07`). Mọi bản cập nhật thử trên nhóm nhỏ có hoàn tác trước khi mở rộng và có quy trình ngừng trợ lý cũ sạch sẽ.

### P5. Enterprise Security, Compliance & Adoption · Vành đai mạng, pháp lý, mô hình tổ chức và mở rộng

- **P5.1 · Network Perimeter & Ephemeral Identity `[Hạ tầng Bảo mật Mạng]`:** Dựng hàng rào mạng một chiều chống rò rỉ dữ liệu ra ngoài (`VPC-SC`). Cấp chứng chỉ định danh ngắn hạn tự xoay vòng (`SPIFFE` và `SPIRE`) cùng thẻ ủy quyền thu hẹp dần quyền hạn qua từng bước để ngăn mượn quyền (luật `G04`).
- **P5.2 · Regulatory Compliance & Org Kill Switch `[Chính sách Pháp lý & Ngắt 3 Tầng]`:** Đáp ứng khung pháp lý trí tuệ nhân tạo quốc tế như Đạo luật AI châu Âu và khung quản trị rủi ro Hoa Kỳ. Gắn rõ trách nhiệm giải trình cấp tổ chức (kế thừa từ `D3C.2`) và nối dây công tắc ngắt khẩn 3 tầng từ tác nhân, công cụ tới mô hình.
- **P5.3 · Operating Model & Workforce Enablement `[Mô hình Tổ chức & Đào tạo]`:** Tổ chức đội nền tảng ở trung tâm kết hợp chuyên viên nhúng tại từng phòng ban (giữ tỷ lệ một người giám sát 3 đến 5 trợ lý). Phân nhóm hỗ trợ theo mức tin cậy và đào tạo lại nhân sự gắn với lộ trình nhân lực.
- **P5.4 · Legacy Integration & Staged Rollout `[Lộ trình Chuyển đổi]`:** Kết nối AI vào hệ thống phần mềm cũ theo 4 bước thay thế dần có đường lùi an toàn. Đo tốc độ giao sản phẩm thực tế để thoát khỏi bẫy thử nghiệm kéo dài và chỉ mở rộng tự chủ qua từng chặng kiểm chứng.

---

## Phần 5 - Quy trình thiết kế và mô hình bóc tách công việc 8 yếu tố

### Mô hình bóc tách mỗi bước công việc thành 8 yếu tố

Trước khi lắp công cụ, bạn cần chia nhỏ công việc hằng ngày thành từng bước. Mỗi bước phải trả lời đủ 8 câu hỏi sau:

- **Yếu tố 1 (Nguồn cung cấp):** Dữ liệu bước này lấy từ người dùng, từ máy nội bộ hay từ bên ngoài với mức tin cậy nào?
- **Yếu tố 2 (Đầu vào cụ thể):** Bước này nhận đúng định dạng tệp nào và những thông tin nào là bắt buộc phải có?
- **Yếu tố 3 (Cơ chế xử lý):** Phần nào giao cho mã cố định, phần nào giao cho AI đọc hiểu, phần nào giao cho con người và có được bỏ qua bước duyệt hay không?
- **Yếu tố 4 (Kết quả đầu ra):** Bước này phải tạo ra tệp hay bảng dữ liệu theo cấu trúc nào?
- **Yếu tố 5 (Người nhận tiếp theo):** Nhân viên nào hoặc bước công việc nào nhận trực tiếp kết quả vừa tạo ra?
- **Yếu tố 6 (Tác động nghiệp vụ):** Kết quả này giúp gì cho mục tiêu chung và sẽ đo bằng con số nào sau khi chạy?
- **Yếu tố 7 (Bộ mẫu kiểm tra):** Dùng bộ đáp án chuẩn và tiêu chí chấm điểm nào để kiểm tra riêng bước này?
- **Yếu tố 8 (Theo dõi và lưu trữ):** Theo dõi tiến độ, số lượng ca chạy, lỗi phát sinh và lưu kết quả ở thư mục nào?

### Quy trình thiết kế và triển khai gồm 6 giai đoạn

- **Giai đoạn 0 (Khảo sát và sàng lọc):** Quan sát nhu cầu làm việc thật, rồi chạy 5 điều kiện lọc để bỏ các việc không cần AI. Thử giải quyết bằng câu lệnh chuẩn trước, tính chi phí nhân 10 đến 20 lần và chốt quy mô là cá nhân, nhóm nhỏ hay doanh nghiệp.
- **Giai đoạn 1 (Bóc tách 8 yếu tố):** Chia nhỏ quy trình thành từng bước và điền đủ 8 yếu tố ở trên. Khoanh tròn rõ những điểm nhạy cảm bắt buộc có người phê duyệt trước khi chạy tiếp.
- **Giai đoạn 2 (Tìm và tái sử dụng):** Rà soát kho trợ lý, kỹ năng và công thức có sẵn trong hệ thống. Ưu tiên dùng lại ngay hoặc bọc lớp kết nối từ đồ sẵn có, chỉ xây mới phần chưa từng có.
- **Giai đoạn 3 (Lắp ghép kiến trúc):** Chọn dạng đóng gói phù hợp gồm kỹ năng đơn lẻ, dây chuyền cố định, trợ lý tự chủ hay gói bọc ứng dụng ngoài. Lắp đúng khối kỹ thuật theo 17 luật phân ranh giới `G01..G17` và tạo tệp khai báo cấu trúc chuẩn.
- **Giai đoạn 4 (Kiểm lỗi và duyệt thiết kế):** Nạp bản thiết kế vào phần mềm quản trị kiến trúc để chạy tự động 16 quy tắc kiểm lỗi. Đối chiếu với danh sách 27 lỗi hay gặp ngoài đời rồi trình con người xem xét, ký duyệt trực tiếp.
- **Giai đoạn 5 (Kiểm thử mù và bàn giao):** Chạy kiểm thử tự động trên dữ liệu thật mà không dùng kết quả giả lập. Đưa qua bộ phận độc lập chấm trên bộ đề ẩn gồm 60% mẫu để tinh chỉnh và 40% giữ kín làm đề thi mù (khớp với `D2C.4`), sau đó bàn giao vận hành và đặt lịch rà soát định kỳ gỡ phần thừa.

## Kiểm tra đối chiếu và nguồn gốc

- **Đối chiếu đủ với tài liệu gốc:** Toàn bộ 4 nhóm nguyên lý – 20 lời khuyên cụ thể (`3-3-8-6`), 37 khối kỹ thuật, 22 hoạt động kỷ luật, 20 khối doanh nghiệp, 8 yếu tố bóc tách và 6 giai đoạn đều khớp 1:1 với [Bản chốt 4 nhóm – 20 lời khuyên](06_PRINCIPLES_4_GROUPS_20_GUIDELINES_FINAL.md), [Đặc tả tổng thể V4.5](SPEC_AGENTIC_AI_FRAMEWORK_4x11_8_5_5_MASTER_V4_4.md), [Từ điển 283 thực thể](02_TERMINOLOGY_GLOSSARY_SSOT.md), [Quy trình thiết kế 6 pha](03_UNIFIED_AGENT_DESIGN_PROCESS_6_PHASES.md) và Chuẩn Đặt tên MECE & Tiến hóa Ontology.
- **Vị trí tham chiếu ưu tiên:** Được khai báo là tài liệu tham chiếu số 1 trong [`ai4all`](../../skills/ai4all/SKILL.md) và lập chỉ mục tại [`docs/framework/README.md`](README.md).
