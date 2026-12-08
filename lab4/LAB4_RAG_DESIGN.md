# LAB 4: THIẾT KẾ PHÂN HỆ TRA CỨU TRI THỨC RAG VÀ GHI QUYẾT ĐỊNH KIẾN TRÚC (ADR)

**Hệ thống:** Intelligent Medical Record System (IMRS) — Tính năng *"Trợ lý tra cứu phác đồ"*  
**Ngữ cảnh:** Kho ~5.000 tài liệu PDF nội bộ gồm 2 loại: *phác đồ chuyên môn* (chỉ dành cho bác sĩ) và *tài liệu hướng dẫn dành cho bệnh nhân*.

---

## Nhiệm vụ 1: Phân tích Architectural Drivers cho phân hệ RAG

Sau khi cung cấp `context-pack.md` (tổng hợp từ Lab 1–3) cho AI, nhóm/sinh viên đối chiếu từng dòng kết quả của AI với Lab 1:
- **AI bỏ sót:** Driver ẩn danh dữ liệu nhạy cảm (`PIIRedactor`) trước khi gửi ngữ cảnh sang LLM; driver khả năng thay thế mô hình embedding (`Modifiability`).
- **AI diễn đạt chưa sát:** Driver phân quyền ban đầu chỉ nêu chung chung "chống truy cập trái phép", chưa gắn với 2 nhóm tài liệu (*bác sĩ* vs *bệnh nhân*) trong Lab 4.
- **Không có số liệu tự đặt:** Toàn bộ con số hiệu năng (`100 kết nối đồng thời`, `TTFT <= 3 giây`, `truy xuất < 2 giây`, `< 3 giây` failover, `5.000 PDF`, `1 RTX 4090`, `15.000 USD`, `4 tháng`) đều truy vết trực tiếp về Lab 1 và bối cảnh Lab 4.

### Bảng Architectural Drivers phân hệ RAG

| Mã | Nhóm | Mô tả | Liên quan ASR / Ràng buộc Lab 1 | Mức ưu tiên | Nguồn |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FR01** | Functional | Hệ thống tiếp nhận và nạp khoảng 5.000 tài liệu PDF nội bộ (phác đồ chuyên môn và tài liệu bệnh nhân). | Bối cảnh Lab 4 | High | AI đề xuất – giữ nguyên |
| **FR02** | Functional | Trích xuất văn bản, chia đoạn (chunking), sinh embedding và lưu vector kèm metadata (`allowed_role`, `doc_id`, `section`). | Bối cảnh RAG Lab 4 | High | AI đề xuất – giữ nguyên |
| **FR03** | Functional | Bác sĩ đặt câu hỏi bằng ngôn ngữ tự nhiên và nhận câu trả lời có trích dẫn nguồn tài liệu. | UC02 (Lab 1) | High | AI đề xuất – giữ nguyên |
| **FR04** | Functional | Tìm kiếm top-k đoạn liên quan theo độ đo Cosine, có lọc quyền truy cập theo vai trò. | UC02 & Bối cảnh Lab 4 | High | AI đề xuất – giữ nguyên |
| **FR05** | Functional | Nếu không tìm thấy tài liệu phù hợp, hệ thống thông báo *"Không tìm thấy phác đồ liên quan"* thay vì để LLM tự suy diễn. | UC02 Alternate Flow 1 (Lab 1) | High | AI đề xuất – giữ nguyên |
| **QA01** | Performance | Ở cao điểm 100 kết nối đồng thời, truy xuất dữ liệu `< 2 giây`, thời gian bắt đầu stream phản hồi (TTFT) `<= 3 giây`, không sập hay trễ quá `5 giây`. | QA01 (Lab 1) | High | AI đề xuất – giữ nguyên |
| **QA02** | Security | Ngăn người dùng truy xuất tài liệu ngoài phạm vi vai trò được xác thực phía server; `0%` rò rỉ dữ liệu, phát hiện & ngăn chặn `< 1 giây`, ghi nhật ký bảo mật `100%`. | QA02 (Lab 1) & phân quyền Lab 4 | High | AI đề xuất – SV sửa |
| **QA03** | Security | Toàn bộ quy trình nạp, nhúng (embedding), lưu vector và suy luận LLM không gửi dữ liệu y tế ra ngoài mạng nội bộ bệnh viện. | TC02, BC03 (Lab 1) | High | AI đề xuất – giữ nguyên |
| **QA04** | Security | `PIIRedactor` phải che/ẩn danh thông tin định danh cá nhân (PII) trong ngữ cảnh và câu hỏi trước khi đưa vào `PromptBuilder` và LLM nội bộ. | QA02, UC01 (Lab 1) & Lab 2 | High | SV bổ sung |
| **QA05** | Modifiability | Cho phép thay thế mô hình embedding (ví dụ nâng cấp model tiếng Việt/đa ngôn ngữ) thông qua giao diện `EmbeddingService` mà không phải sửa `QueryOrchestrator` hoặc `VectorDBConnector`. | Yêu cầu Modifiability (Lab 4) | Medium | SV bổ sung |
| **QA06** | Availability | Khi LLM nội bộ mất kết nối đột ngột, phát hiện `< 3 giây` và chuyển sang mô hình dự phòng ngoại tuyến `< 3 giây`. | QA03 (Lab 1) | High | AI đề xuất – giữ nguyên |
| **TC01** | Technical Constraint | Triển khai trên máy chủ nội bộ có sẵn 1 GPU NVIDIA RTX 4090 (24GB VRAM). | TC01 (Lab 1) | High | AI đề xuất – giữ nguyên |
| **BC01** | Business Constraint | Tổng ngân sách tối đa 15.000 USD và hoàn thành, kiểm thử lâm sàng trong vòng 4 tháng. | BC01, BC02 (Lab 1) | High | AI đề xuất – giữ nguyên |

---

## Nhiệm vụ 2: So sánh phương án thiết kế và kiểm chứng khẳng định của AI

### D1 — Kho lưu trữ vector (Vector Database)

| Tiêu chí | Qdrant (Tự triển khai nội bộ) | pgvector (Mở rộng trên PostgreSQL sẵn có) | Managed Cloud Vector DB |
| :--- | :--- | :--- | :--- |
| **Độ trễ / Hiệu năng** | Tối ưu chuyên biệt cho ANN (HNSW), hỗ trợ payload indexing và pre-filtering hiệu quả. | Hỗ trợ chỉ mục HNSW và IVFFlat ngay trong PostgreSQL, có iterative index scans. | Tùy nhà cung cấp và băng thông Internet. |
| **Bảo mật (PII)** | Triển khai 100% trong mạng nội bộ bệnh viện. | Triển khai 100% trong mạng nội bộ bệnh viện. | **Vi phạm TC02/BC03:** dữ liệu vector/metadata rời khỏi mạng bệnh viện. |
| **Chi phí** | Miễn phí phần mềm (Apache 2.0), tốn chi phí vận hành thêm 1 container/dịch vụ. | Tận dụng PostgreSQL sẵn có (Lab 2), không phát sinh chi phí phần mềm mới. | Chi phí thuê bao định kỳ theo dung lượng/truy vấn. |
| **Độ phức tạp vận hành** | Trung bình: cần giám sát, cấu hình backup snapshot riêng cho Qdrant. | Thấp: dùng chung quy trình backup/giám sát với PostgreSQL hiện tại. | Thấp về hạ tầng nhưng phụ thuộc nhà cung cấp. |
| **Khả năng thay thế (Modifiability)** | Giao tiếp qua `VectorDBConnector` (Lab 2), tách biệt hoàn toàn khỏi CSDL quan hệ. | Gắn chặt với PostgreSQL và extension `pgvector`. | Phụ thuộc API riêng của nhà cung cấp. |
| **Phù hợp ràng buộc** | **Đạt** (nhất quán với `Qdrant` đã thiết kế ở Lab 2). | Đạt, nhưng cần tinh chỉnh khi lọc metadata hẹp. | **Loại (vi phạm ràng buộc PII).** |

→ **Chọn:** **Qdrant tự triển khai nội bộ** (chi tiết tại [ADR-0001](../adr/0001-chon-vector-store.md)).

### D2 — Dịch vụ Embedding (Embedding Service)

| Tiêu chí | Mô hình Embedding mã nguồn mở đa ngôn ngữ chạy nội bộ | Cloud Embedding API |
| :--- | :--- | :--- |
| **Độ trễ** | Thấp và ổn định trong mạng LAN; cần cân đối VRAM/CPU với LLM trên RTX 4090. | Phụ thuộc kết nối Internet và giới hạn tốc độ (rate limit) của nhà cung cấp. |
| **Bảo mật (PII)** | **An toàn:** toàn bộ văn bản phác đồ và câu hỏi xử lý tại chỗ. | **Vi phạm TC02/BC03:** văn bản y tế và câu hỏi bác sĩ phải gửi ra Internet. |
| **Chi phí** | Không tốn phí API theo token; tận dụng hạ tầng máy chủ nội bộ. | Phát sinh chi phí liên tục theo số token nạp và truy vấn. |
| **Độ phức tạp vận hành** | Cần đóng gói dịch vụ nội bộ (`EmbeddingService`) và quản lý phiên bản model. | Thấp: chỉ gọi REST API. |
| **Khả năng thay thế** | Cao: chuẩn hóa qua interface `EmbeddingService` (đáp ứng `QA05`). | Phụ thuộc định dạng vector/kích thước chiều của nhà cung cấp. |
| **Phù hợp ràng buộc** | **Đạt.** | **Loại (vi phạm ràng buộc PII).** |

→ **Chọn:** **Mô hình Embedding mã nguồn mở đa ngôn ngữ chạy nội bộ** (đóng gói sau interface `EmbeddingService` để đảm bảo `QA05`).

### D3 — Cơ chế phân quyền truy xuất (Access Control in RAG)

| Tiêu chí | Pre-filter (Lọc metadata ngay trong truy vấn vector) | Post-filter (Truy xuất top-k rồi mới lọc) | Tách Collection riêng theo vai trò |
| :--- | :--- | :--- | :--- |
| **Bảo mật (QA02)** | Cao: dữ liệu ngoài quyền không bao giờ lọt vào tập ứng viên trả về ứng dụng. | Thấp hơn: dữ liệu trái quyền xuất hiện trong kết quả trung gian trước khi lọc ở tầng ứng dụng. | Cao: tách biệt vật lý theo collection. |
| **Độ trễ / Hiệu năng** | Tốt khi đánh payload index cho trường `allowed_role`. | Kém ổn định: nếu phải lấy `top-M` lớn để bù hao hụt sau lọc sẽ tăng độ trễ. | Nhanh trên từng collection nhỏ. |
| **Đảm bảo đủ top-k** | Luôn trả đủ `k` kết quả hợp lệ (nếu kho có đủ `k` đoạn thuộc quyền). | **Có thể trả về `< k` kết quả** (thậm chí 0 kết quả) nếu top-k ban đầu chứa nhiều tài liệu bị lọc bỏ. | Đủ `k` trong collection tương ứng. |
| **Độ phức tạp vận hành** | Thấp: 1 collection duy nhất, thêm payload index cho `allowed_role`. | Trung bình: phải tự viết logic retry/oversampling khi thiếu `k`. | Cao: nhân bản dữ liệu nếu tài liệu dùng chung cho nhiều vai trò, khó đồng bộ khi cập nhật. |
| **Khả năng mở rộng** | Dễ thêm vai trò mới (ví dụ `nurse`, `pharmacist`) chỉ bằng metadata. | Dễ thêm metadata nhưng khó chỉnh hệ số oversampling. | Phức tạp: thêm vai trò phải tạo thêm collection và pipeline nạp mới. |

→ **Chọn:** **Pre-filter kết hợp xác thực vai trò phía máy chủ (`AccessPolicy`)** (chi tiết tại [ADR-0002](../adr/0002-co-che-phan-quyen-truy-xuat.md)).

### Kiểm chứng khẳng định kỹ thuật của AI & phát hiện vi phạm PII

1. **Nhận diện vi phạm PII:** AI đã nhận diện đúng việc sử dụng *Managed Cloud Vector DB* và *Cloud Embedding API* vi phạm trực tiếp ràng buộc `TC02`/`BC03` (dữ liệu không rời mạng nội bộ). Tuy nhiên, ở bản nháp đầu của D3, AI chưa nhấn mạnh rằng điều kiện lọc `allowed_role` bắt buộc phải lấy từ phiên đăng nhập phía server thay vì tham số client gửi lên.
2. **Bảng kiểm chứng 4 khẳng định kỹ thuật:**

| # | Khẳng định kỹ thuật của AI | Kết quả kiểm chứng | Nguồn đối chiếu chính thức |
| :--- | :--- | :--- | :--- |
| 1 | Qdrant hỗ trợ lọc payload ngay trong quá trình tìm kiếm vector (pre-filtering) kết hợp chỉ mục HNSW mà không cần tách collection. | **Đúng** | Qdrant Documentation – *Filtering* & *Indexing (Payload Index)* (`qdrant.tech/documentation/concepts/filtering/`): Qdrant hỗ trợ filterable HNSW index áp dụng điều kiện payload trong lúc duyệt đồ thị. |
| 2 | `pgvector` không hỗ trợ lọc metadata bằng `WHERE` kết hợp chỉ mục vector, hoặc không đảm bảo kết quả khi lọc. | **Sai** (nếu AI khẳng định không hỗ trợ) / **Đúng một phần** (nếu chỉ nói cần chú ý cấu hình) | `pgvector` official README (`github.com/pgvector/pgvector` – mục *Filtering* & *Iterative Index Scans*): pgvector hỗ trợ lọc `WHERE` cùng HNSW/IVFFlat và từ bản 0.8.0 có `iterative_scan` để giảm tình trạng thiếu kết quả khi điều kiện lọc chọn lọc cao. |
| 3 | Qdrant có thể triển khai hoàn toàn cục bộ (on-premise) qua container/binary và lưu dữ liệu bền vững trên ổ đĩa nội bộ. | **Đúng** | Qdrant Documentation – *Quickstart / Installation*: hỗ trợ Docker/local storage mount trực tiếp trên hạ tầng nội bộ, không yêu cầu kết nối cloud. |
| 4 | Trong phân quyền RAG, `post-filter` có nguy cơ làm thiếu số lượng kết quả `top-k` trả về cho bước ghép prompt. | **Đúng** | Tài liệu kỹ thuật hệ thống RAG & Qdrant Filtering: lọc sau khi đã chốt `top-k` ứng viên làm số lượng còn lại `<= k`. |

### Giải thích chuyên sâu: Pre-filter vs Post-filter và chiến thuật *Authorize Actors*

- **Vì sao Pre-filter an toàn hơn đối với chiến thuật *Authorize Actors*:** Chiến thuật *Authorize Actors* (Bass, Clements & Kazman) yêu cầu xác thực danh tính và quyền của tác nhân **trước** khi cho phép truy cập tài nguyên. Với **Pre-filter** (kết hợp `AccessPolicy` phía máy chủ giải mã vai trò từ JWT/Session), điều kiện `allowed_role` được áp dụng ngay tại tầng truy vấn dữ liệu trong Qdrant; các đoạn văn bản không thuộc quyền của người dùng **không bao giờ được đọc lên hay đi vào bộ nhớ của `QueryOrchestrator`**. Ngược lại, **Post-filter** cho phép lớp ứng dụng nhận về các đoạn văn bản nhạy cảm trước khi lọc — nếu có lỗi logic, ngoại lệ hoặc log debug trung gian, dữ liệu trái quyền có nguy cơ bị rò rỉ.
- **Vì sao Post-filter có thể trả về ít hơn `k` kết quả:** Giả sử cần `k = 5` đoạn phác đồ cho bệnh nhân, nhưng trong kho 5.000 tài liệu có nhiều phác đồ chuyên môn dành riêng cho bác sĩ mang độ tương đồng Cosine rất cao với câu hỏi. Khi dùng **Post-filter**, Vector DB chỉ lấy đúng 5 đoạn gần nhất (ví dụ 4 đoạn của bác sĩ + 1 đoạn của bệnh nhân), sau đó bộ lọc ứng dụng loại bỏ 4 đoạn không hợp lệ → kết quả còn lại chỉ có **1 đoạn (`< k`)** (hoặc 0 đoạn), dẫn đến thiếu ngữ cảnh cho LLM hoặc kích hoạt nhầm thông báo *"Không tìm thấy phác đồ liên quan"*.

---

## Nhiệm vụ 3: Sơ đồ kiến trúc RAG và rà soát lỗi AI

*(Các sơ đồ dưới đây hiển thị trực tiếp bằng Mermaid; mã nguồn PlantUML tương ứng cho từng hình được đặt tại phần **Phụ lục** cuối tài liệu).*

### Hình 1: Sơ đồ luồng kiến trúc phân hệ RAG (Ingestion & Query)

```mermaid
flowchart LR
    subgraph Ingestion["Luồng nạp tri thức (Ingestion Pipeline)"]
        A["Tài liệu PDF phác đồ<br/>(Nội bộ)"] -->|"Đọc tệp nội bộ"| B["RecordParser"]
        B -->|"Văn bản sạch"| C["Chunker"]
        C -->|"Các đoạn văn bản + metadata"| D1["EmbeddingService"]
        D1 -->|"gRPC: Vector + allowed_role"| V1["VectorDBConnector"]
        V1 -->|"gRPC/HTTP: Upsert"| E[("Qdrant<br/>(VectorStore + Payload Index)")]
    end

    subgraph Query["Luồng truy vấn (Query Pipeline)"]
        U["Bác sĩ / Bệnh nhân"] -->|"HTTPS/REST + Auth Token"| AP["AccessPolicy<br/>(Server-side AuthZ)"]
        AP -->|"Vai trò đã xác thực"| Q["QueryOrchestrator"]
        Q <-->|"Kiểm tra cache (Redis)"| RC["ResponseCache"]
        Q -->|"gRPC: Câu hỏi"| D2["EmbeddingService"]
        D2 -->|"Vector câu hỏi"| Q
        Q -->|"gRPC: top-k + Pre-filter allowed_role"| V2["VectorDBConnector"]
        V2 <-->|"gRPC/HTTP: Filtered HNSW Search"| E
        Q -->|"Ngữ cảnh thô"| PII["PIIRedactor"]
        PII -->|"Ngữ cảnh đã ẩn danh PII"| P["PromptBuilder"]
        P -->|"HTTP/REST (LAN): Prompt"| L["LLM nội bộ<br/>(RTX 4090)"]
        L -->|"HTTP/REST: Câu trả lời + trích dẫn"| Q
        Q -.->|"Ghi log bất đồng bộ"| AL["AuditLogger<br/>(PostgreSQL AILog)"]
    end
```

### Hình 2: Sơ đồ tuần tự kịch bản truy vấn có lọc quyền và trích dẫn

```mermaid
sequenceDiagram
    autonumber
    actor Doc as Bác sĩ
    participant AP as AccessPolicy (Server)
    participant Q as QueryOrchestrator
    participant RC as ResponseCache
    participant Emb as EmbeddingService
    participant VDB as VectorDBConnector (Qdrant)
    participant PII as PIIRedactor
    participant PB as PromptBuilder
    participant LLM as LLM nội bộ
    participant Audit as AuditLogger

    Doc->>AP: HTTPS/REST: Gửi câu hỏi + JWT Token
    AP->>AP: Xác thực token, trích xuất role = "doctor"
    AP->>Q: Chuyển câu hỏi + verified_role

    Q->>RC: Kiểm tra cache (hash câu hỏi + verified_role)
    alt Cache Hit
        RC-->>Q: Trả về câu trả lời đã lưu kèm trích dẫn
        Q-->>Audit: Ghi log truy vấn (cache_hit=true)
        Q-->>Doc: Trả về câu trả lời có trích dẫn
    else Cache Miss
        Q->>Emb: gRPC: Tạo vector nhúng cho câu hỏi
        Emb-->>Q: Trả về query_vector
        Q->>VDB: gRPC: Search(query_vector, top_k=5, filter={allowed_role: "doctor"})
        VDB-->>Q: Trả về danh sách đoạn phù hợp

        alt Không tìm thấy tài liệu phù hợp (kết quả rỗng)
            Q-->>Audit: Ghi log truy vấn (status=NO_DOCUMENT_FOUND)
            Q-->>Doc: Thông báo "Không tìm thấy phác đồ liên quan"
        else Tìm thấy tài liệu phù hợp
            Q->>PII: Kiểm tra và ẩn danh PII trong câu hỏi & đoạn trích
            PII-->>Q: Ngữ cảnh sạch (đã che PII)
            Q->>PB: Ghép ngữ cảnh + yêu cầu trích dẫn nguồn
            PB-->>Q: Prompt hoàn chỉnh
            Q->>LLM: HTTP/REST: Sinh câu trả lời (stream TTFT)
            LLM-->>Q: Phản hồi kèm trích dẫn [doc_id, section]
            Q->>RC: Lưu kết quả vào cache theo role
            Q-->>Audit: Ghi log truy vấn (doc_ids, latency, role)
            Q-->>Doc: Stream câu trả lời có trích dẫn nguồn
        end
    end
```

### 3. Danh sách lỗi đã phát hiện và sửa trong sơ đồ do AI sinh

| # | Hạng mục kiểm tra | Lỗi trong bản nháp AI | Cách sinh viên đã sửa |
| :--- | :--- | :--- | :--- |
| 1 | Nhất quán tên thành phần với Lab 2–3 | AI dùng tên `DocumentParser` và gọi trực tiếp `VectorStore`, bỏ qua `VectorDBConnector`. | Đổi `DocumentParser` → `RecordParser`, bổ sung `VectorDBConnector` làm lớp kết nối tới `Qdrant` đúng chuẩn Lab 2. |
| 2 | Bảo mật `PIIRedactor` & `AccessPolicy` | AI đặt thiếu `PIIRedactor` trước `PromptBuilder` và mặc định truyền tham số `role` từ phía client. | Bổ sung `AccessPolicy` ở phía máy chủ để xác thực JWT/Session; đặt `PIIRedactor` ngay trước `PromptBuilder` và `LLM nội bộ`. |
| 3 | Thành phần giám sát & hiệu năng | Thiếu `AuditLogger` (yêu cầu ghi log 100% của `QA02`) và `ResponseCache` (hỗ trợ `QA01` TTFT `<= 3s`). | Bổ sung `AuditLogger` ghi nhận bất đồng bộ vào `AILog` và `ResponseCache` kiểm tra theo `(câu hỏi, role)`. |
| 4 | Nhãn giao thức trên mũi tên | Nhiều mũi tên chỉ ghi hành động chung chung, thiếu giao thức truyền thông. | Bổ sung nhãn giao thức rõ ràng: `HTTPS/REST`, `gRPC`, `HTTP/REST (LAN)`. |
| 5 | Luồng ngoại lệ trong Sequence Diagram | Sơ đồ ban đầu chỉ có luồng thành công (happy path), thiếu xử lý khi kho RAG không có tài liệu phù hợp (`FR05`). | Bổ sung khối `alt` xử lý trường hợp kết quả rỗng để trả về thông báo *"Không tìm thấy phác đồ liên quan"* thay vì gọi LLM. |

---

## Nhiệm vụ 4: Ghi quyết định kiến trúc (ADR) & PoC kiểm chứng

- **ADR-0001:** [0001-chon-vector-store.md](../adr/0001-chon-vector-store.md) — Chọn `Qdrant` tự triển khai nội bộ.
- **ADR-0002:** [0002-co-che-phan-quyen-truy-xuat.md](../adr/0002-co-che-phan-quyen-truy-xuat.md) — Chọn cơ chế `Pre-filter` theo `allowed_role` xác thực qua `AccessPolicy` phía server.
- **Mở rộng tùy chọn (PoC Python chuẩn):** [rag_poc.py](./rag_poc.py) — Mô phỏng Rule-Based Embedder 5 chiều chuẩn hóa L2, tính Cosine Similarity và lọc `allowed_role` trên 5 tài liệu mẫu với 3 câu hỏi thử nghiệm.

---

## Phụ lục: Mã nguồn PlantUML tương ứng từng hình

> Bạn có thể dán từng đoạn mã dưới đây vào máy chủ PlantUML trực tuyến hoặc `kroki.io` để kết xuất ảnh PNG/SVG.

### Phụ lục A — Mã PlantUML tạo **Hình 1 (Sơ đồ luồng kiến trúc phân hệ RAG)**

```plantuml
@startuml
title IMRS - Kiến trúc phân hệ RAG (Ingestion & Query)
left to right direction
skinparam componentStyle uml2
skinparam shadowing false

package "Luồng nạp tri thức (Ingestion Pipeline)" {
  file "Tài liệu PDF phác đồ\n(Nội bộ)" as PDF
  component "RecordParser" as Parser
  component "Chunker" as Chunker
  component "EmbeddingService" as Emb1
  component "VectorDBConnector" as VConn1
  database "Qdrant\n(VectorStore + Payload Index)" as Qdrant
}

package "Luồng truy vấn (Query Pipeline)" {
  actor "Bác sĩ / Bệnh nhân" as User
  component "AccessPolicy\n(Server-side AuthZ)" as AP
  component "QueryOrchestrator" as Orch
  database "ResponseCache\n(Redis)" as Cache
  component "EmbeddingService" as Emb2
  component "VectorDBConnector" as VConn2
  component "PIIRedactor" as PII
  component "PromptBuilder" as PB
  component "LLM nội bộ\n(RTX 4090)" as LLM
  database "AuditLogger\n(PostgreSQL AILog)" as Audit
}

PDF --> Parser : Đọc tệp nội bộ
Parser --> Chunker : Văn bản sạch
Chunker --> Emb1 : Các đoạn + metadata
Emb1 --> VConn1 : gRPC: Vector + allowed_role
VConn1 --> Qdrant : gRPC/HTTP: Upsert

User --> AP : HTTPS/REST + Auth Token
AP --> Orch : Vai trò đã xác thực
Orch <--> Cache : Kiểm tra cache
Orch --> Emb2 : gRPC: Câu hỏi
Emb2 --> Orch : Vector câu hỏi
Orch --> VConn2 : gRPC: top-k + Pre-filter allowed_role
VConn2 <--> Qdrant : gRPC/HTTP: Filtered HNSW Search
Orch --> PII : Ngữ cảnh thô
PII --> PB : Ngữ cảnh đã ẩn danh PII
PB --> LLM : HTTP/REST (LAN): Prompt
LLM --> Orch : HTTP/REST: Câu trả lời + trích dẫn
Orch ..> Audit : Ghi log bất đồng bộ
@enduml
```

### Phụ lục B — Mã PlantUML tạo **Hình 2 (Sơ đồ tuần tự truy vấn RAG có lọc quyền)**

```plantuml
@startuml
title IMRS - Sequence Diagram truy vấn RAG có lọc quyền & trích dẫn
autonumber
skinparam shadowing false
skinparam responseMessageBelowArrow true

actor "Bác sĩ" as Doc
control "AccessPolicy\n(Server)" as AP
control "QueryOrchestrator" as Q
database "ResponseCache" as RC
participant "EmbeddingService" as Emb
database "VectorDBConnector\n(Qdrant)" as VDB
control "PIIRedactor" as PII
control "PromptBuilder" as PB
participant "LLM nội bộ" as LLM
database "AuditLogger" as Audit

Doc -> AP : HTTPS/REST: Gửi câu hỏi + JWT Token
AP -> AP : Xác thực token, trích xuất role = "doctor"
AP -> Q : Chuyển câu hỏi + verified_role
activate Q

Q -> RC : Kiểm tra cache (hash câu hỏi + verified_role)
alt Cache Hit
  RC --> Q : Trả về câu trả lời đã lưu kèm trích dẫn
  Q --> Audit : Ghi log truy vấn (cache_hit=true)
  Q --> Doc : Trả về câu trả lời có trích dẫn
else Cache Miss
  Q -> Emb : gRPC: Tạo vector nhúng cho câu hỏi
  Emb --> Q : Trả về query_vector
  Q -> VDB : gRPC: Search(query_vector, top_k=5, filter={allowed_role: "doctor"})
  VDB --> Q : Trả về danh sách đoạn phù hợp

  alt Không tìm thấy tài liệu phù hợp
    Q --> Audit : Ghi log truy vấn (status=NO_DOCUMENT_FOUND)
    Q --> Doc : Thông báo "Không tìm thấy phác đồ liên quan"
  else Tìm thấy tài liệu phù hợp
    Q -> PII : Ẩn danh PII trong câu hỏi & đoạn trích
    PII --> Q : Ngữ cảnh sạch
    Q -> PB : Ghép ngữ cảnh + yêu cầu trích dẫn nguồn
    PB --> Q : Prompt hoàn chỉnh
    Q -> LLM : HTTP/REST: Sinh câu trả lời (stream TTFT)
    LLM --> Q : Phản hồi kèm trích dẫn [doc_id, section]
    Q -> RC : Lưu kết quả vào cache theo role
    Q --> Audit : Ghi log truy vấn (doc_ids, latency, role)
    Q --> Doc : Stream câu trả lời có trích dẫn nguồn
  end
end
deactivate Q
@enduml
```
