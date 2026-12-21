# 📋 QUY TRÌNH VẬN HÀNH TIÊU CHUẨN (SOP): [TÊN QUY TRÌNH]

> **Mã Quy Trình:** `SOP-[MÃ-SỐ]` | **Phiên bản:** `v1.0`  
> **Bộ phận chủ trì:** [Tên Phòng Ban / Đơn Vị]  
> **Cấp độ tự động hóa:** Hybrid Workflow (Kết hợp Agent Tự động & Con người kiểm duyệt)  

---

## 1. 🎯 MỤC ĐÍCH & PHẠM VI ÁP DỤNG

- **Mục đích:** [Giải thích ngắn gọn lý do quy trình này ra đời và mục tiêu cần đạt được].
- **Phạm vi:** Áp dụng cho toàn bộ hoạt động [nêu rõ lĩnh vực].
- **Đầu vào (Inputs):** [Danh sách tài liệu, dữ liệu cần nạp].
- **Đầu ra (Outputs):** [Danh sách sản phẩm, báo cáo cần bàn giao].

---

## 2. 🗺️ SƠ ĐỒ LUỒNG DẪN TRUYỀN (WORKFLOW TOPOLOGY)

```mermaid
flowchart TD
    Node1["<b>1. TIẾP NHẬN HỒ SƠ</b><br/>(Hệ thống tự động trích xuất)"]
    Node2["<b>2. THẨM ĐỊNH KỸ THUẬT</b><br/>(Worker Agent nạp Chuyên Môn)"]
    Node3{"<b>3. CỔNG DUYỆT RỦI RO</b><br/>(Delta = 0 & Điểm >= 90?)"}
    Node4["<b>4. PHÊ DUYỆT CẤP QUẢN LÝ</b><br/>(Human-in-the-Loop)"]
    Node5["<b>5. XUẤT BẢN & LƯU TRỮ</b><br/>(Tự động hóa hoàn tất)"]
    FailNode["<b>BÁO LỖI & YÊU CẦU BỔ SUNG</b>"]

    Node1 --> Node2 --> Node3
    Node3 -->|Đạt chuẩn| Node4
    Node3 -->|Chưa đạt| FailNode
    Node4 -->|Chấp thuận| Node5
    Node4 -->|Từ chối| FailNode
```

---

## 3. 📝 CÁC BƯỚC THỰC HIỆN CHI TIẾT

### Bước 1: Tiếp nhận & Kiểm tra Tính Hợp lệ Đầu vào
- **Người thực hiện:** Hệ thống tự động / Ingestion Node.
- **Thao tác:** Quét định dạng file, kiểm tra các trường dữ liệu bắt buộc theo Schema.
- **Tiêu chuẩn đạt:** Không thiếu trường dữ liệu cốt lõi nào.

### Bước 2: Thẩm Định Nhận Thức Chuyên Sâu
- **Người thực hiện:** AI Worker Subagent (Nạp Skill nghiệp vụ chuyên trách).
- **Thao tác:** Đối chiếu các quy chuẩn, phát hiện các điểm bất thường hoặc gian lận.
- **Tiêu chuẩn đạt:** Xuất bản Bản ghi nhận xét chi tiết kèm dẫn chứng cụ thể.

### Bước 3: Cổng Kiểm Soát Chất Lượng (DoD Gate)
- **Người thực hiện:** Script kiểm toán tự động.
- **Thao tác:** Chạy thuật toán đối soát, tính toán độ lệch số học (Delta).
- **Quy tắc chặn:** Nếu phát hiện sai lệch số học $\ne 0$, dừng quy trình và thông báo ngay lập tức.

### Bước 4: Phê Duyệt Của Người Có Thẩm Quyền (Human-in-the-Loop)
- **Người thực hiện:** Cán bộ quản lý / Human Operator.
- **Thao tác:** Xem trước bản Diff báo cáo, bấm nút Approve hoặc Reject.

### Bước 5: Đóng Gói, Lưu Trữ & Bàn Giao
- **Người thực hiện:** Script xuất bản tự động.
- **Thao tác:** Đăng ký vào Master Ledger, lưu file vào kho SSOT và gửi thông báo qua kênh truyền thông.

---

## 4. ⚖️ TRÁCH NHIỆM & ĐIỀU KHOẢN MIỄN TRỪ
- Cán bộ quản lý chịu trách nhiệm cuối cùng đối với các quyết định phê duyệt.
- AI Agent chịu trách nhiệm về độ chính xác của các bản tóm tắt trích xuất và tính nhất quán với tài liệu gốc.
