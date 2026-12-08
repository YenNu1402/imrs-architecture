# Context Pack — Intelligent Medical Record System (IMRS)

> Gói ngữ cảnh chuẩn tổng hợp từ **Lab 1, Lab 2, Lab 3** dùng làm `[BỐI CẢNH]` cho các prompt kiến trúc ở Lab 4–7.

## 1. Tổng quan hệ thống & Use Cases chính (Lab 1)

**Hệ thống:** Intelligent Medical Record System (IMRS) — Hệ thống Bệnh án Thông minh cho phép bác sĩ tải lên bệnh án không cấu trúc (PDF, ảnh chụp đơn thuốc, tệp âm thanh lời dặn), tự động trích xuất thực thể y khoa (NER), và tra cứu phác đồ điều trị thông qua giao diện chat AI.

- **UC01 — Tải lên & trích xuất bệnh án:** Bác sĩ tải lên hồ sơ; hệ thống che thông tin định danh bệnh nhân (PII), tách thực thể y khoa (triệu chứng, chẩn đoán, thuốc) và lưu trữ sau khi bác sĩ xác nhận.
- **UC02 — Tra cứu phác đồ điều trị với AI:** Bác sĩ đặt câu hỏi bằng ngôn ngữ tự nhiên; hệ thống tìm đoạn phác đồ phù hợp trong kho nội bộ, gửi sang LLM nội bộ xử lý và trả về câu trả lời có trích dẫn nguồn.
  - *Alternate Flow 1:* Không tìm thấy tài liệu phù hợp → thông báo *"Không tìm thấy phác đồ liên quan"*, tránh AI tự suy diễn (hallucination).
  - *Alternate Flow 2:* Quá tải / lỗi LLM chính → chuyển sang mô hình dự phòng kèm thông báo *"Hệ thống quá tải, hiện sẽ sử dụng mô hình dự phòng"*.

## 2. Ràng buộc kỹ thuật & kinh doanh (Lab 1)

| Mã | Loại | Mô tả ràng buộc |
| :--- | :--- | :--- |
| **TC01** | Technical Constraint | Chạy trên cụm máy chủ nội bộ của bệnh viện có sẵn **1 GPU NVIDIA RTX 4090 (24GB VRAM)**. |
| **TC02** | Technical Constraint | **Bảo mật PII:** Dữ liệu y tế của bệnh nhân tuyệt đối không được gửi ra ngoài mạng Internet của bệnh viện theo luật an toàn dữ liệu y tế quốc gia. |
| **BC01** | Business Constraint | Ngân sách dự án tối đa **15.000 USD**. |
| **BC02** | Business Constraint | Hoàn thành và kiểm thử lâm sàng trong vòng **4 tháng**. |
| **BC03** | Business Constraint | Dữ liệu bệnh nhân chỉ sử dụng trong nội bộ, không gửi ra ngoài mạng bệnh viện. |

## 3. Kịch bản Thuộc tính Chất lượng — ASR (Lab 1)

| Mã | Thuộc tính | Kịch bản tóm tắt (6 thành phần CMU SEI) | Response Measure (Chỉ số mục tiêu) |
| :--- | :--- | :--- | :--- |
| **QA01** | Performance | Bác sĩ gửi câu hỏi tra cứu phác đồ trong điều kiện cao điểm (**100 kết nối đồng thời**); hệ thống truy xuất tài liệu và bắt đầu stream phản hồi (TTFT). | TTFT `<= 3 giây`; truy xuất dữ liệu `< 2 giây`; không sập hay trễ quá `5 giây`. |
| **QA02** | Security | Người dùng không có thẩm quyền gửi SQL Injection hoặc Prompt Injection trong môi trường bình thường nhằm trích xuất bệnh án bệnh nhân khác. | `0%` rò rỉ dữ liệu; phát hiện và ngăn chặn `< 1 giây`; ghi nhật ký bảo mật `100%`. |
| **QA03** | Availability | Dịch vụ LLM nội bộ mất kết nối đột ngột khi đang xử lý trực tuyến; hệ thống tự động chuyển sang mô hình backup ngoại tuyến. | Phát hiện mất kết nối `< 3 giây`; chuyển sang mô hình backup `< 3 giây`. |

## 4. Thành phần kiến trúc hiện có (Lab 2 & Lab 3)

- **Kiến trúc tĩnh (Lab 2 — Layered View & MVC Model):**
  - *Presentation Layer / View & Controller:* `WebUIController` (Controller), `SpeechInterface` (View), `QueryOrchestrator` (Controller).
  - *Business Logic Layer / Model:* `RecordParser` (hiện thực `IRecordParser`, xử lý `PatientRecord`, `MedicalEntities`, `MedicalEntity`, `ParseStatus`), `PIIRedactor`.
  - *Persistence Layer / Model:* `RelationalDBConnector`, `VectorDBConnector`.
  - *Database Layer / Model:* `PostgreSQL` (chứa `Patient`, `MedicalRecord`, `AILog`), `Qdrant`.
- **Kiến trúc động & Triển khai (Lab 3 — C&C View, Sequence & Deployment):**
  - `Webclient (Browser)` (`HTTPS :443`) → `APIGateway (Reverse Proxy)` (`HTTP/REST :8000`) → `IMRS Backend (REST service)` (`AMQP :5672`) → `MessageQueue (RabbitMQ)` + `Dead-Letter Queue (DLQ)` → `TranscriptionWorker (Python + Whisper STT)` (`SQL/TCP :5432`) → `PostgreSQL`.
  - Hạ tầng triển khai nội bộ (`MẠNG NỘI BỘ BỆNH VIỆN` có `Firewall egress deny-all`): `Máy trạm bác sĩ`, `Application Server (Linux)`, `GPU Server (1 × NVIDIA RTX 4090 – 24GB VRAM)`, `Database Server` (`PostgreSQL :5432`, `Qdrant :6333-6334`).
