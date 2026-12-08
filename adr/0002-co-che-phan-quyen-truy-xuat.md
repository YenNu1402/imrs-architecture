# ADR-0002: Cơ chế phân quyền truy xuất trong phân hệ RAG

## Status

Accepted (2026-12-09)

## Context

Kho tri thức RAG của IMRS (~5.000 PDF) chứa hai nhóm tài liệu có mức độ nhạy cảm khác nhau:
1. **Phác đồ chuyên môn:** Chỉ bác sĩ có thẩm quyền mới được phép truy xuất.
2. **Tài liệu hướng dẫn bệnh nhân:** Bệnh nhân và bác sĩ đều có thể tra cứu.

Theo `QA02` (Lab 1), hệ thống phải đảm bảo `0%` rò rỉ dữ liệu ngoài quyền hạn, phát hiện/ngăn chặn `< 1 giây` và ghi nhật ký bảo mật `100%`. Đồng thời theo `QA01`, độ trễ truy xuất phải `< 2 giây` và đảm bảo trả đủ ngữ cảnh (`top-k`) để LLM sinh câu trả lời chính xác, có trích dẫn.

## Decision

Áp dụng cơ chế **Pre-filter theo metadata (`allowed_role`) ngay trong truy vấn Qdrant**, kết hợp bắt buộc với thành phần **`AccessPolicy` ở phía máy chủ**:
- `AccessPolicy` xác thực token/session (JWT) của người dùng ở backend để trích xuất vai trò thực (`verified_role`), tuyệt đối không tin tham số `role` do client tự khai báo.
- `QueryOrchestrator` truyền `verified_role` xuống `VectorDBConnector` để Qdrant lọc ngay trong chỉ mục trước khi trả về `top-k` đoạn văn bản.

## Alternatives Considered

1. **Post-filter (Truy xuất `top-k` rồi mới lọc ở tầng ứng dụng):**
   - *Lý do loại bỏ:* Dữ liệu trái quyền (ví dụ phác đồ bác sĩ) vẫn có thể lọt vào tập kết quả trung gian từ Vector DB trả về backend, làm tăng bề mặt rủi ro rò rỉ (trái tinh thần chiến thuật *Authorize Actors*). Đồng thời, sau khi lọc bỏ các đoạn không hợp lệ, số kết quả còn lại có thể ít hơn `k` (thậm chí bằng 0), gây thiếu ngữ cảnh cho LLM.
2. **Tách Collection riêng theo từng vai trò (Separate Collections):**
   - *Lý do loại bỏ:* Các tài liệu dùng chung cho cả bác sĩ và bệnh nhân phải nhân bản ở nhiều collection, gây lãng phí dung lượng, phức tạp hóa luồng nạp (`Ingestion`) và dễ phát sinh lỗi đồng bộ khi cập nhật hoặc thu hồi tài liệu. Nếu mở rộng thêm vai trò mới (điều dưỡng, dược sĩ), số lượng collection sẽ tăng khó kiểm soát.

## Consequences

- **Hệ quả tích cực:**
  - Bảo vệ chặt chẽ theo chiến thuật *Authorize Actors*: tài liệu ngoài quyền không bao giờ rời khỏi Qdrant để đi vào `QueryOrchestrator` hay `PromptBuilder`.
  - Đảm bảo trả đủ `top-k` kết quả hợp lệ cho người dùng mà không cần logic oversampling phức tạp.
  - Chỉ cần duy trì một collection thống nhất, dễ dàng mở rộng thêm vai trò mới qua metadata.
- **Hệ quả tiêu cực / Rủi ro (SV tự phân tích):**
  - **Phụ thuộc chặt vào độ chính xác của metadata khi nạp (Ingestion):** Nếu quá trình gán nhãn `allowed_role` ở bước `RecordParser`/`Chunker` bị gán nhầm (ví dụ gán nhầm phác đồ chuyên môn thành `patient`), cơ chế Pre-filter sẽ không thể tự phát hiện và vẫn trả tài liệu đó cho bệnh nhân.
  - **Nguy cơ quá tải chỉ mục nếu có nhiều điều kiện lọc phức hợp:** Khi số lượng trường metadata cần lọc tăng lên trong tương lai (theo khoa, theo bác sĩ, theo thời gian hiệu lực), cần đánh payload index bổ sung để tránh suy giảm hiệu năng HNSW.
- **Việc cần làm tiếp theo:**
  - Bổ sung bước kiểm duyệt/xác nhận `allowed_role` trước khi nạp tài liệu vào Qdrant.
  - Viết test tự động kiểm tra `AccessPolicy` từ chối mọi `role` giả mạo từ client và `AuditLogger` ghi nhận đầy đủ các truy vấn bị từ chối hoặc không tìm thấy tài liệu.
