# ADR-0001: Chọn kho lưu trữ vector cho phân hệ RAG

## Status

Accepted (2026-12-09)

## Context

Hệ thống IMRS bổ sung phân hệ **Trợ lý tra cứu phác đồ** dựa trên kiến trúc RAG với quy mô khoảng **5.000 tài liệu PDF nội bộ** (phác đồ chuyên môn cho bác sĩ và tài liệu hướng dẫn cho bệnh nhân). Quyết định lựa chọn Vector Database phải đáp ứng các drivers và ràng buộc từ Lab 1–4:

- **TC02 / BC03 (Bảo mật PII):** Dữ liệu y tế và nội dung phác đồ tuyệt đối không được rời khỏi mạng nội bộ bệnh viện.
- **QA01 (Hiệu năng):** Đáp ứng 100 kết nối đồng thời với thời gian truy xuất dữ liệu `< 2 giây` và TTFT `<= 3 giây`.
- **QA02 (Phân quyền):** Hỗ trợ lọc tài liệu theo vai trò (`allowed_role`) một cách an toàn và chính xác.
- **Tính nhất quán kiến trúc (Lab 2):** Kiến trúc phân lớp ở Lab 2 đã định nghĩa thành phần `VectorDBConnector` kết nối tới `Qdrant` ở tầng Database.
- **TC01 / BC01:** Chạy trên máy chủ nội bộ (1 GPU RTX 4090), ngân sách 15.000 USD, thời gian hoàn thành 4 tháng.

## Decision

Chọn **Qdrant (phiên bản tự triển khai nội bộ – On-premise)** làm kho lưu trữ vector cho phân hệ RAG, giao tiếp thông qua lớp trừu tượng `VectorDBConnector` đã thiết kế ở Lab 2. Toàn bộ dữ liệu vector và metadata (`allowed_role`, `doc_id`, `section`) được lưu trữ trên ổ đĩa nội bộ của máy chủ bệnh viện và đánh chỉ mục payload cho trường `allowed_role`.

## Alternatives Considered

1. **pgvector (mở rộng trên PostgreSQL sẵn có):**
   - *Lý do loại bỏ:* Dù tận dụng được PostgreSQL đang dùng cho dữ liệu quan hệ (`Patient`, `MedicalRecord`, `AILog`), việc dùng chung một instance CSDL cho cả truy vấn giao dịch (OLTP) và tìm kiếm vector cường độ cao khi có 100 kết nối đồng thời dễ gây tranh chấp I/O và RAM. Ngoài ra, việc tách riêng Qdrant đã được thống nhất trong Layered View của Lab 2.
2. **Managed Cloud Vector Database (Pinecone, Zilliz Cloud, v.v.):**
   - *Lý do loại bỏ:* Vi phạm trực tiếp ràng buộc kỹ thuật `TC02` và ràng buộc kinh doanh `BC03` vì phải gửi dữ liệu vector và văn bản/metadata y tế ra ngoài mạng nội bộ bệnh viện qua Internet, đồng thời phát sinh chi phí thuê bao định kỳ.

## Consequences

- **Hệ quả tích cực:**
  - Tuân thủ tuyệt đối ràng buộc `TC02`/`BC03` (100% dữ liệu nằm trong mạng nội bộ).
  - Duy trì sự nhất quán hoàn toàn với `VectorDBConnector` và `Qdrant` trong Lab 2.
  - Hỗ trợ tự nhiên chỉ mục HNSW kết hợp payload pre-filtering với độ trễ thấp, phục vụ tốt mục tiêu truy xuất `< 2 giây` (`QA01`).
- **Hệ quả tiêu cực / Rủi ro (SV tự phân tích):**
  - **Tăng gánh nặng vận hành và bảo trì:** Đội ngũ CNTT bệnh viện phải triển khai, giám sát tài nguyên RAM/Disk và thiết lập lịch sao lưu (snapshot) riêng cho Qdrant song song với PostgreSQL.
  - **Rủi ro lệch dữ liệu (Stale / Orphaned Vectors):** Nếu bản ghi hoặc quyền truy cập tài liệu trong PostgreSQL thay đổi/xóa nhưng không đồng bộ kịp sang Qdrant, kết quả tìm kiếm RAG có thể trả về đoạn văn bản cũ hoặc sai phạm vi quyền.
  - **Suy giảm chất lượng/độ trễ khi lọc quá hẹp:** Nếu tỷ lệ tài liệu thỏa điều kiện filter rất nhỏ trong tập vector lớn, đồ thị HNSW có thể phải duyệt sâu hơn để tìm đủ `top-k` kết quả, làm tăng nhẹ độ trễ truy vấn nếu không đánh payload index đúng cách.
- **Việc cần làm tiếp theo:**
  - Thiết lập Payload Index cho trường `allowed_role` trong Qdrant ngay khi khởi tạo collection.
  - Bổ sung cơ chế đồng bộ trạng thái (hoặc re-index định kỳ) giữa `RecordParser` / `PostgreSQL` và `Qdrant`.
  - Thiết lập cron backup snapshot Qdrant hàng ngày vào vùng lưu trữ nội bộ.
