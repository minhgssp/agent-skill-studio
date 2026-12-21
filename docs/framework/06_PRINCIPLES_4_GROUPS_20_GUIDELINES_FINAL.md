# 4 Nhóm Nguyên Lý — 20 Lời Khuyên Cụ Thể (Bản Chốt V4.5 · `4x20 | 8-5-5`)

> **Trạng thái:** Bản chuẩn chính thức (`Final SSOT`) thay thế tầng triết lý `4x11` (`P01..P11`) từ phiên bản `V4.5`.  
> **Tính chất:** Đây là 4 nhóm nguyên lý định hướng tùy chọn (*optional guidelines*), giúp người thiết kế tự soi chiếu bài toán thay vì quy tắc ép buộc cứng nhắc.

---

## Nhóm 1 (`Ax1`): Chọn đúng việc cho AI (*Choosing the Right Tasks for AI*)

**Câu hỏi cốt lõi:** *Việc này có nên giao cho AI không?*

- **`P01` — Màng lọc hiệu quả kinh tế:** AI tốn chi phí thiết kế, xây dựng, đào tạo và duy trì, nên không phải việc nào giao cho AI cũng có lời.
- **`P02` — Màng lọc năng lực và phân vai:** Không phải việc nào AI cũng làm tốt; cần phân vai trò phù hợp cho phần mềm, mã truyền thống hoặc con người.
- **`P03` — Màng lọc mức độ tường minh của nghiệp vụ:** Việc gì chính con người còn chưa biết cách làm thì AI cũng khó có thể làm được.

---

## Nhóm 2 (`Ax2`): Xây kiến trúc Gọn và Bền (*Lean & Durable Architecture*)

**Câu hỏi cốt lõi:** *Xây dựng AI sao cho nhẹ mà dùng được lâu, dễ bảo trì và nâng cấp?*

- **`P04` — Tách khối độc lập:** Chia nhỏ hệ thống thành các khối cấu trúc độc lập để dễ nâng cấp khi một thành phần thay đổi (nghiệp vụ, đầu ra, mô hình...).
- **`P05` — Nạp vừa đủ (Lean):** Chỉ nạp vừa đủ những gì AI cần để hoàn thành công việc (vừa đủ ngữ cảnh, vừa đủ khối chức năng), không thừa không thiếu; nếu AI đã làm tốt và ổn định thì không lắp thêm thành phần mới.
- **`P06` — Gỡ bỏ phần thừa khi mô hình thông minh lên:** Khi mô hình ngày càng thông minh, các hướng dẫn, rào chắn hoặc bước trung gian từng dùng cho mô hình cũ có thể trở thành thừa thãi và là gánh nặng, cần chủ động gỡ bỏ.

---

## Nhóm 3 (`Ax3`): Tự chủ và Ràng buộc (*Autonomy & Guardrails*)

**Câu hỏi cốt lõi:** *Làm sao để AI tự làm việc nhưng ít sai hơn, hậu quả nhỏ hơn và dễ khắc phục khi có sự cố?*

- **`P07` — Cung cấp đầy đủ thông tin và cơ chế tự kiểm tra:** Giống như bất kỳ nhân sự nào, hãy cung cấp cho AI đủ bối cảnh và tài liệu cần thiết để hoàn thành việc; quan trọng hơn, hãy thiết kế thêm cơ chế tự kiểm tra (như bảng tiêu chí đánh giá, mẫu tham chiếu hoặc công cụ rà soát) để AI tự biết mình làm đúng hay sai trước khi trả kết quả.
- **`P08` — Đặt giới hạn rõ ràng cho phạm vi hành động:** Hãy thiết kế các rào chắn và giới hạn quyền hạn để AI không thể tự khuếch đại lỗi sai; việc gỡ bỏ hoàn toàn rào chắn dễ đẩy người dùng vào những rủi ro khó đo đếm.
- **`P09` — Cảnh giác với dữ liệu từ bên ngoài:** Khi đọc email, trang web hay tài liệu lạ, AI có thể bị cài cắm câu chữ vô tình hoặc cố ý dẫn đi chệch nhiệm vụ hoặc làm lộ thông tin; nguyên lý này khuyến nghị không mặc định xem dữ liệu từ bên ngoài là lệnh điều khiển đáng tin cậy.
- **`P10` — Chấp nhận AI có thể sai và lỗi có thể tích lũy:** Nội dung nguyên lý này là nhận thức rõ AI không đúng trăm phần trăm và có thể mắc lỗi ở một thời điểm nào đó; qua nhiều bước chạy nối tiếp, sai lệch nhỏ ban đầu có thể khuếch đại thành hậu quả lớn (*sai một ly, đi một dặm*), nên cần chủ động dự phòng từ trước.
- **`P11` — AI không chịu trách nhiệm, con người thì có:** AI có thể nhận lỗi và hỗ trợ sửa sai, nhưng người gánh chịu hậu quả cuối cùng về pháp lý, tài chính và uy tín rốt cuộc vẫn là con người.
- **`P12` — Sao lưu dữ liệu theo chuẩn 3-2-1:** Nguyên lý này gợi ý duy trì 3 bản sao dữ liệu (1 bản đang dùng và 2 bản dự phòng), lưu trên 2 loại phương tiện khác nhau và giữ ít nhất 1 bản tách biệt vật lý (như lưu trữ đám mây hoặc ổ cứng đặt nơi khác) để có sẵn đường lui khi mất hoặc hỏng dữ liệu.
- **`P13` — Lưu vết lịch sử và minh bạch quá trình làm việc:** Hãy thiết kế để AI ghi chép lại lịch sử thao tác, nêu rõ lý do đằng sau từng quyết định và sao lưu trước các bước thay đổi lớn, giúp con người dễ lần ngược nguyên nhân và khôi phục trạng thái cũ.
- **`P14` — Dừng chân trước các quyết định quan trọng:** Trước các thao tác khó hoặc không thể rút lại (đăng bài công khai, xóa tệp, thanh toán dịch vụ, gửi tài liệu cho khách hàng), hãy thiết kế để AI dừng lại chờ con người trực tiếp đọc, kiểm tra và đưa ra quyết định.

---

## Nhóm 4 (`Ax4`): Nâng cấp và Huấn luyện (*Upgrading & Training*)

**Câu hỏi cốt lõi:** *Làm sao để cải thiện chất lượng của AI qua thời gian?*

- **`P15` — Chia nhỏ khi làm sai rồi mở rộng từng bước:** Khi AI làm chưa đạt, nguyên nhân thường do đầu việc quá lớn hoặc hướng dẫn chưa đủ rõ. Nguyên lý này gợi ý chia nhỏ bài toán để giảm độ khó, làm chắc từng phần nhỏ rồi mới mở rộng dần phạm vi.
- **`P16` — Làm tốt từng phần nền tảng trước khi thêm phần mới:** Hãy tập trung cải thiện rõ rệt một yếu tố tại một thời điểm (như bổ sung ngữ cảnh đầy đủ, viết lại câu lệnh rõ nghĩa hơn hoặc đổi sang mô hình phù hợp hơn) thay vì lắp thêm hàng loạt thành phần nâng cao cùng lúc, giúp bạn đo được đúng tác động của từng thay đổi.
- **`P17` — Chất lượng hơn số lượng:** Việc đưa vào hàng nghìn trang tài liệu hay hàng trăm mẫu thử thường kém hiệu quả hơn so với một bộ dữ liệu mẫu sạch, chất lượng cao cùng những bản hướng dẫn cô đọng.
- **`P18` — Phân vai và chuyên môn hóa khi mở rộng:** Khi cần nâng cấp thêm năng lực mới, hãy tách thành các kỹ năng hoặc trợ lý chuyên biệt có điều hướng theo tình huống thay vì nhồi thêm vào một con duy nhất; việc gom tất cả vào một chỗ có thể tiện lúc đầu nhưng dễ làm phình bộ nhớ, khiến hệ thống cồng kềnh và khó bảo trì.
- **`P19` — Tích lũy kho dữ liệu kiểm chứng:** Hãy thiết kế thói quen lưu lại các lỗi sai kèm bản sửa đã kiểm chứng để làm bộ đề kiểm thử cho những lần nâng cấp sau; cho kỹ năng hoặc trợ lý chạy lại trên bộ đề này giúp phát hiện lỗi lặp lại và cho phép AI tự kiểm tra đối chiếu thay con người.
- **`P20` — Tránh vá tủ (Overfitting) và khái quát hóa cải tiến:** Việc viết chỉ dẫn riêng lẻ cho từng tình huống nhỏ sẽ nhanh chóng làm phình kho hướng dẫn. Nguyên lý này khuyến nghị chỉ ghi luật riêng cho các lỗi đặc trưng, phổ biến nhất; còn lại nên tìm quy luật chung để khái quát hóa cho tinh gọn, hoặc dùng mã lập trình xử lý dứt điểm thay vì nhồi thêm vào câu lệnh.

---

## Bảng Tổng Hợp Phân Bổ `4 x 20` (`3 – 3 – 8 – 6`)

| Mã nhóm | Tên nhóm nguyên lý | Tên tiếng Anh | Câu hỏi bao trùm | Số lượng | Mã lời khuyên |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **`Ax1`** | Chọn đúng việc cho AI | Choosing the Right Tasks for AI | Việc này có nên giao cho AI không? | 3 | `P01..P03` |
| **`Ax2`** | Xây kiến trúc Gọn và Bền | Lean & Durable Architecture | Xây dựng AI sao cho nhẹ mà dùng được lâu, dễ bảo trì và nâng cấp? | 3 | `P04..P06` |
| **`Ax3`** | Tự chủ và Ràng buộc | Autonomy & Guardrails | Làm sao để AI tự làm việc nhưng ít sai hơn, hậu quả nhỏ hơn và dễ khắc phục khi có sự cố? | 8 | `P07..P14` |
| **`Ax4`** | Nâng cấp và Huấn luyện | Upgrading & Training | Làm sao để cải thiện chất lượng của AI qua thời gian? | 6 | `P15..P20` |
