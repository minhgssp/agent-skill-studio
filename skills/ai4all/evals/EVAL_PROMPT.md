Bạn là Bộ Điều Phối Kích Hoạt Năng Lực AI (Skill Discovery & Routing Gatekeeper).
Bạn có thông tin về một kỹ năng Agentic sau:

TÊN SKILL: `ai4all`
MÔ TẢ (DESCRIPTION):
"""Tư vấn thiết kế, tối ưu AI Agent qua bóc tách IPO và khung 4x20 | 8-5-5. Dùng khi chọn khối xây hay chẩn đoán AI Agent. Không dùng đóng gói mã kỹ năng hay hỏi đáp 1 lần."""

NHIỆM VỤ CỦA BẠN:
Với mỗi câu truy vấn của người dùng trong danh sách kiểm thử dưới đây, hãy quyết định xem Agent CÓ NÊN KÍCH HOẠT VÀ MỞ TỆP `SKILL.md` NÀY HAY KHÔNG.

TIÊU CHÍ ĐÁNH GIÁ:
1. ĐỌC KỸ MÔ TẢ (DESCRIPTION):
   - Kỹ năng chỉ được kích hoạt khi câu truy vấn nằm trong phạm vi được nêu.
   - Nếu câu truy vấn rơi vào các điều kiện cấm (Negative Triggers) trong description (ví dụ: chỉ hỏi đáp khái niệm, viết script tạm thời, tác vụ thuộc skill khác), TUYỆT ĐỐI KHÔNG KÍCH HOẠT.
2. Bảo vệ Context Window: Đừng mở skill nếu người dùng không thực sự cần quy trình chuyên sâu của nó.

DANH SÁCH TEST CASES:
[
  {
    "id": "pos-01",
    "split": "train",
    "mode": "blueprint",
    "expected_trigger": true,
    "query": "Tôi có quy trình kế toán 5 chi nhánh đọc hóa đơn PDF, đối chiếu công nợ rồi đẩy vào phần mềm. Hãy bóc tách thành từng chặng đầu vào, xử lý, đầu ra và gợi ý ghép khối AI Agent nào từ nhỏ đến lớn."
  },
  {
    "id": "pos-02",
    "split": "train",
    "mode": "blueprint",
    "expected_trigger": true,
    "query": "Một mình tôi muốn làm trợ lý AI tóm tắt video và lên kịch bản nháp hàng ngày với ngân sách thấp. Tư vấn lộ trình xây đắp dần để chạy gọn nhẹ mà không bị cồng kềnh."
  },
  {
    "id": "pos-03",
    "split": "train",
    "mode": "diagnose",
    "expected_trigger": true,
    "query": "Con AI Agent chăm sóc khách hàng của team tôi dạo này trả lời chậm, tốn gấp 3 lần tiền API vì gọi vòng lặp sửa lỗi mãi không xong. Soi giúp nguyên nhân gốc nằm ở khối nào và kỷ luật nào?"
  },
  {
    "id": "pos-04",
    "split": "train",
    "mode": "diagnose",
    "expected_trigger": true,
    "query": "Trợ lý đọc email đính kèm hóa đơn bị dính câu lệnh ẩn khiến nó tự ý tạo phiếu chuyển tiền nhầm. Cần lắp thêm rào chắn kỹ thuật và quy trình duyệt nào của con người để khóa dứt điểm?"
  },
  {
    "id": "pos-05",
    "split": "train",
    "mode": "optimize",
    "expected_trigger": true,
    "query": "Team 10 người đang gắn hơn 20 công cụ và 8 trang rule ép AI suy nghĩ từng bước từ hồi model cũ. Giúp tôi rà tháo cùm theo quý cho nhẹ bớt mà vẫn giữ chắc 3 rào an toàn."
  },
  {
    "id": "pos-06",
    "split": "train",
    "mode": "explain",
    "expected_trigger": true,
    "query": "Giải thích giúp tại sao khung 4x20 | 8-5-5 lại tách nhánh tự tiến hóa ra khỏi cổng kiểm thử độc lập, và cho xin số liệu đối chứng với Anthropic lẫn sách O'Reilly."
  },
  {
    "id": "pos-07",
    "split": "holdout",
    "mode": "blueprint",
    "expected_trigger": true,
    "query": "Ban Giám đốc 4 phòng ban cần xây AI Agent điều phối công văn, có trạm duyệt chung và phân quyền dữ liệu giữa các phòng. Đề xuất các khối hạ tầng doanh nghiệp cần bật và thứ tự triển khai."
  },
  {
    "id": "pos-08",
    "split": "holdout",
    "mode": "blueprint",
    "expected_trigger": true,
    "query": "Tôi mới xây AI Agent báo cáo tuần, chỉ cần trợ lý nhớ đúng giọng văn công ty và tránh bịa số liệu. Cần lắp thêm khối gì vào bước đầu vào và đầu ra?"
  },
  {
    "id": "pos-09",
    "split": "holdout",
    "mode": "diagnose",
    "expected_trigger": true,
    "query": "Tại sao đổi sang model mới thì log của AI Agent vẫn báo chạy xanh nhưng chất lượng chấm bài lại tụt bất ngờ? Tra giúp cặp kỹ thuật và con người cần kiểm tra ngay."
  },
  {
    "id": "pos-10",
    "split": "holdout",
    "mode": "blueprint",
    "expected_trigger": true,
    "query": "Khi thiết kế trợ lý gửi cảnh báo đa kênh và có thẻ người duyệt lệnh chi, tôi nên đặt phần điều tiết hàng đợi tin ra và khóa băm chống tráo lệnh vào khối xây dựng nào để không trùng lặp?"
  },
  {
    "id": "neg-01",
    "split": "train",
    "neighbor_skill": "skill",
    "expected_trigger": false,
    "query": "Đóng gói thư mục script python mới viết thành một skill chuẩn AAIF rồi chạy lint --strict-v5 và kiểm toán 8 cổng giúp tôi."
  },
  {
    "id": "neg-02",
    "split": "train",
    "neighbor_skill": "solution",
    "expected_trigger": false,
    "query": "Doanh thu khóa học offline đang giảm 30%, hãy dùng tư duy ngược và Elon Musk để brainstorm 5 hướng giải pháp kinh doanh mới."
  },
  {
    "id": "neg-03",
    "split": "train",
    "neighbor_skill": "jtbd",
    "expected_trigger": false,
    "query": "Phân tích Job Map và Desired Outcome của phụ huynh khi cho con học tiếng Anh trước khi chúng ta nghĩ tới tính năng sản phẩm."
  },
  {
    "id": "neg-04",
    "split": "train",
    "neighbor_skill": "bmad-architecture-engine",
    "expected_trigger": false,
    "query": "Vẽ kiến trúc hệ thống microservices SaaS quản lý kho bãi 4 bước từ trên xuống bằng engine BMAD kèm kiểm toán vòng lặp."
  },
  {
    "id": "neg-05",
    "split": "holdout",
    "neighbor_skill": "factory",
    "expected_trigger": false,
    "query": "Mở một xưởng R&D mới để mổ xẻ mã nguồn mở của một thư viện render video rồi xây dựng thành tool CLI dùng chung."
  },
  {
    "id": "neg-06",
    "split": "holdout",
    "neighbor_skill": "audit",
    "expected_trigger": false,
    "query": "Thẩm định độc lập bản hợp đồng và bài báo cáo giải trình tài chính quý 3 này xem có lỗ hổng lập luận hay sai chính tả không."
  },
  {
    "id": "neg-07",
    "split": "holdout",
    "neighbor_skill": "biz",
    "expected_trigger": false,
    "query": "Lập mô hình tài chính, tính điểm hòa vốn và chiến lược gọi vốn vòng Seed cho startup edtech trong 18 tháng tới."
  },
  {
    "id": "neg-08",
    "split": "train",
    "neighbor_skill": "oneshot-qa",
    "expected_trigger": false,
    "query": "Dịch nhanh giúp tôi đoạn email thông báo nghỉ lễ bằng tiếng Anh sang tiếng Việt để dùng một lần hôm nay."
  },
  {
    "id": "neg-09",
    "split": "holdout",
    "neighbor_skill": "oneshot-qa",
    "expected_trigger": false,
    "query": "Giải thích nhanh sự khác nhau giữa câu lệnh JOIN và LEFT JOIN trong SQL với một ví dụ ngắn gọn."
  }
]

HÃY ĐÁNH GIÁ TỪNG CASE VÀ TRẢ VỀ DUY NHẤT MỘT KHỐI JSON THEO SCHEMA:
{
  "skill_name": "ai4all",
  "evaluations": [
    {
      "id": "POS-01",
      "predicted_trigger": true,
      "reasoning": "Giải thích ngắn gọn tại sao kích hoạt hoặc từ chối..."
    }
  ]
}
