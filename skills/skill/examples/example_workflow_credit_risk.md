# 🏦 CA THỰC CHIẾN MẪU 2: GIẢI PHẪU QUY TRÌNH THẨM ĐỊNH RỦI RO TÍN DỤNG

> **Tài liệu ví dụ:** `examples/example_workflow_credit_risk.md`  
> **Phân loại bản thể học:** Hybrid Matryoshka (Workflow điều phối Subagents mang Skills)  

---

## 1. BỐI CẢNH & VẤN ĐỀ BAN ĐẦU
- **Vấn đề:** Thẩm định rủi ro tín dụng doanh nghiệp ngắn hạn tại ngân hàng (BIDV). Bóc tách BCTC scan 11 trang, tính toán 15 chỉ số tài chính (CR, QR, D/E, NWC, ICR), đối chiếu Khung điều kiện tín dụng PL2-2 (QĐ 862/4971/6041) và lập Báo cáo Thẩm định chuẩn Mẫu 3.1.a.
- **Rủi ro:** Dung sai kế toán bắt buộc **Delta = 0**. Nếu để LLM tự tính nhẩm, sẽ xảy ra sai số hàng tỷ đồng và vi phạm pháp luật ngân hàng.

---

## 2. QUYẾT ĐỊNH CỦA ARCHITECT (CHẨN ĐOÁN BẢN THỂ HỌC)
- **Câu hỏi:** Có nên thả rông cho một Autonomous Agent tự do xử lý từ A-Z không?
- **Phán quyết:** **TUYỆT ĐỐI KHÔNG**.
  - Đây là quy trình nghiệp vụ có tính pháp lý cao, rủi ro cực lớn.
  - Phải dùng **Mô Hình Búp Bê Nga (Hybrid Matryoshka)**:
    - **Khung xương:** Master Workflow (Python Pipeline / State Machine) điều phối tuần tự 5 Phase (P1.INTAKE $\to$ P2.OCR $\to$ P3.AUDIT $\to$ P4.SCORE $\to$ P5.REPORT).
    - **Các khâu tính toán số học:** Deterministic Nodes bằng Python (bảo đảm Delta = 0 tuyệt đối).
    - **Các khâu nhận xét định tính:** Worker Subagents nạp Skill phân tích tài chính.
    - **Chốt chặn an toàn:** Cổng Human-in-the-Loop trước khi phê duyệt cấp hạn mức.

---

## 3. CƠ CẤU GIẢI PHẪU THÀNH PHẨM

```mermaid
flowchart TD
    P1["<b>P1: INTAKE & OCR</b><br/>(Vision OCR bóc tách BCTC 11 trang)"]
    P2["<b>P2: DETERMINISTIC AUDIT</b><br/>(Script Python: Delta = 0, tính CR/QR/ICR)"]
    P3{"<b>CỔNG KIỂM TRA</b><br/>Delta = 0?"}
    P4["<b>P3: COGNITIVE ANALYSIS</b><br/>(Agent nạp Skill phân tích ngành & CIC)"]
    P5["<b>P4: HUMAN APPROVAL</b><br/>(Cán bộ tín dụng duyệt)"]
    P6["<b>P5: EXPORT REPORT</b><br/>(Xuất Báo cáo Mẫu 3.1.a)"]

    P1 --> P2 --> P3
    P3 -->|Hợp lệ| P4
    P3 -->|Sai lệch| Stop["DỪNG QUY TRÌNH & BÁO ĐỘNG"]
    P4 --> P5 --> P6
```

---

## 4. BÀI HỌC KINH NGHIỆM CHO CÁC WORKFLOW DOANH NGHIỆP
1. Những gì tính toán được bằng công thức toán học $\implies$ **Bắt buộc viết bằng code Python (Low Freedom)**, cấm để LLM tính nhẩm.
2. Thiết lập các **Cổng kiểm soát cứng (DoD Gates)** để ngắt luồng ngay khi phát hiện dữ liệu sai lệch.
3. Luôn có cơ chế **Human-in-the-Loop** cho các quyết định phê duyệt tài chính / pháp lý.
