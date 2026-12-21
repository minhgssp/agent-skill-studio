# Connectors

## Cơ Chế Hoạt Động Của Trừu Tượng Hóa Công Cụ (Tool Abstraction)

Các tệp chỉ dẫn kỹ năng và quy trình sử dụng cú pháp tiền tố `~~category` làm **Placeholder** cho bất kỳ công cụ hoặc dịch vụ nào mà người dùng hoặc tổ chức kết nối trong danh mục đó.

Ví dụ:
- `~~project tracker` có thể là Linear, Asana, Jira hoặc ClickUp.
- `~~chat` có thể là Slack, Microsoft Teams hoặc Discord.
- `~~data warehouse` có thể là BigQuery, Snowflake, Databricks hoặc PostgreSQL.
- `~~crm` có thể là HubSpot, Salesforce hoặc Close.

Nhờ cơ chế này, kỹ năng được may đo hoàn toàn **Phi Phụ Thuộc Nhà Cung Cấp (Tool-Agnostic)** — mô tả quy trình thực thi theo bản chất nghiệp vụ chứ không bị gắn cứng vào một sản phẩm phần mềm thương mại cụ thể.

---

## Danh Mục Connectors Của Gói Năng Lực Này

| Danh Mục (Category) | Ký Hiệu Placeholder | Máy Chủ MCP Mặc Định | Các Lựa Chọn Khác Được Hỗ Trợ |
| :--- | :--- | :--- | :--- |
| Quản lý công việc (Project Tracker) | `~~project tracker` | Linear | Asana, Jira, Monday, ClickUp |
| Kênh trao đổi (Chat / Messaging) | `~~chat` | Slack | Microsoft Teams, Discord |
| Kho dữ liệu (Data Warehouse) | `~~data warehouse` | BigQuery | Snowflake, Databricks, PostgreSQL |
| Quản trị quan hệ (CRM) | `~~crm` | HubSpot | Salesforce, Close, Pipedrive |
| Lưu trữ đám mây (Cloud Storage) | `~~cloud storage` | Google Drive | Box, OneDrive, SharePoint, S3 |

---

## Hướng Dẫn Sử Dụng Trong Quy Trình & Kịch Bản

1. **Trong văn bản chỉ dẫn (Runbook / SKILL.md):**
   - Viết: *"Truy vấn danh sách công việc tồn đọng từ `~~project tracker` và gửi báo cáo tóm tắt vào `~~chat`."*
   - Tuyệt đối tránh: *"Mở Jira và gửi tin nhắn vào Slack."*

2. **Khi triển khai thực tế (Customization / Onboarding):**
   - AI hoặc script cài đặt sẽ tự động quét các placeholder `~~` và thay thế bằng tên công cụ thực tế của tổ chức.
   - Kiểm tra tệp cấu hình kết nối `.mcp.json` tương ứng để đảm bảo quyền truy cập API.
