# LAB 5: MÔ HÌNH C4 VÀ CHIẾN THUẬT PHỤC VỤ MÔ HÌNH LLM (MODEL SERVING)

**Hệ thống:** Intelligent Medical Record System (IMRS) — `LLM Serving Gateway`  
**Bối cảnh:** 1 GPU NVIDIA RTX 4090 (24GB VRAM) phục vụ đồng thời *Trợ lý tra cứu phác đồ* (Lab 4) và *Tóm tắt bệnh án*; cao điểm **100 kết nối đồng thời**, **TTFT `<= 3 giây`** (`QA01`); tự chuyển sang mô hình dự phòng `< 3 giây` khi LLM chính mất kết nối (`QA03`).

---

## Nhiệm vụ 1: Chọn và ánh xạ chiến thuật kiến trúc (Tactics Mapping)

Ánh xạ các chiến thuật từ danh mục **Bass, Clements & Kazman** (*Software Architecture in Practice*) vào thành phần của `LLM Serving Gateway`:

| # | Chiến thuật (Chuẩn Bass et al.) | Nhóm chiến thuật | ASR phục vụ | Thành phần hiện thực | Tác động phụ (Trade-off) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Schedule Resources** *(Dynamic Batching)* | Performance – Manage Resources | `QA01` (Throughput giờ cao điểm) | `BatchScheduler` | Tăng độ trễ chờ gom lô (`<= MAX_WAIT_TIME`) cho từng yêu cầu đơn lẻ. |
| 2 | **Introduce Concurrency** *(Async I/O & Streaming)* | Performance – Manage Resources | `QA01` (TTFT `<= 3s`, 100 kết nối) | `RequestRouter`, `BatchScheduler` | Tăng độ phức tạp quản lý trạng thái bất đồng bộ và xử lý backpressure. |
| 3 | **Bound Queue Sizes** *(+ Rate Limiting)* | Performance – Manage Resource Demand | `QA01` (Không sập khi quá tải) | `RateLimiter`, `BatchScheduler` | Từ chối bớt yêu cầu vượt ngưỡng (`429 Too Many Requests`), giảm tính sẵn sàng tức thời với người dùng gửi quá nhanh. |
| 4 | **Maintain Multiple Copies of Data** *(Response Caching)* | Performance – Manage Resource Demand | `QA01` (Giảm tải GPU, tăng tốc TTFT) | `ResponseCache` (Redis) | Tốn thêm RAM cho Redis; có nguy cơ trả câu trả lời cũ nếu phác đồ mới cập nhật chưa xóa cache. |
| 5 | **Heartbeat / Exception Detection** | Availability – Detect Faults | `QA03` (Phát hiện mất kết nối `< 3s`) | `CircuitBreaker`, `MetricsExporter` | Tốn thêm chi phí kiểm tra sức khỏe định kỳ (health check overhead). |
| 6 | **Degradation** *(Mô hình dự phòng)* | Availability – Recover from Faults | `QA03` (Chuyển backup `< 3s`) | `CircuitBreaker`, `Fallback LLM Worker` | Chất lượng và độ chi tiết câu trả lời giảm khi chạy trên mô hình CPU nhỏ hơn. |
| 7 | **Retry** *(Exponential Backoff có giới hạn)* | Availability – Recover from Faults | `QA03` (Khôi phục lỗi tạm thời) | `CircuitBreaker` / `RequestRouter` | Nếu cấu hình số lần retry quá lớn sẽ làm tăng độ trễ đuôi (tail latency) cho bác sĩ. |

**Kiểm chứng thuật ngữ AI:** Trong bản nháp đầu, AI tự đặt tên chiến thuật *"Semantic Caching"* và *"Auto-Fallback Routing"* không có trong danh mục chuẩn của Bass, Clements & Kazman. Sinh viên đã đối chiếu giáo trình và chuẩn hóa lại thành **`Maintain Multiple Copies of Data`** (cho `ResponseCache`) và **`Degradation`** + **`Exception Detection`** (cho `CircuitBreaker` và `Fallback LLM Worker`).

---

## Nhiệm vụ 2: Bộ sơ đồ C4 (C4-PlantUML) và rà soát lỗi AI

### Level 1 — System Context Diagram

```plantuml
@startuml
!include <C4/C4_Context>
title IMRS - System Context Diagram (C4 Level 1)

Person(doctor, "Bác sĩ", "Tải lên bệnh án, tra cứu phác đồ điều trị và xem tóm tắt bệnh án")
Person(patient, "Bệnh nhân", "Tra cứu tài liệu hướng dẫn chăm sóc sức khỏe thuộc phạm vi cho phép")

System(imrs, "Intelligent Medical Record System (IMRS)", "Hệ thống bệnh án thông minh tích hợp NER, RAG tra cứu phác đồ và LLM tóm tắt bệnh án")
System_Ext(his, "Hệ thống HIS Bệnh viện", "Hệ thống quản lý thông tin bệnh viện nội bộ cung cấp danh mục bệnh nhân và lịch khám")

Rel(doctor, imrs, "Tải bệnh án, đặt câu hỏi phác đồ, xem tóm tắt", "HTTPS")
Rel(patient, imrs, "Tra cứu hướng dẫn dành cho bệnh nhân", "HTTPS")
Rel(imrs, his, "Đồng bộ thông tin hành chính / lịch hẹn nội bộ", "HL7/REST (LAN)")

SHOW_LEGEND()
@enduml
```

### Level 2 — Container Diagram

```plantuml
@startuml
!include <C4/C4_Container>
title IMRS - Container Diagram (C4 Level 2)

Person(doctor, "Bác sĩ", "Người dùng chuyên môn")
Person(patient, "Bệnh nhân", "Người dùng hướng dẫn")

System_Boundary(imrs, "IMRS (Mạng nội bộ bệnh viện)") {
    Container(webapp, "Web Application", "SPA / Browser", "Giao diện chat tra cứu phác đồ và tải hồ sơ")
    Container(apigw, "API Gateway", "Nginx / Reverse Proxy", "Định tuyến HTTPS, TLS termination, xác thực phiên")
    Container(backend, "IMRS Backend", "Python / FastAPI", "Chứa RecordParser, AccessPolicy, PIIRedactor, QueryOrchestrator")
    Container(llmgw, "LLM Serving Gateway", "Python / Asyncio", "Điều phối suy luận LLM, gom lô động, cache và circuit breaker")
    Container(vdb, "Vector Store", "Qdrant", "Lưu vector nhúng và metadata allowed_role của 5.000 PDF")
    Container(pg, "Relational Database", "PostgreSQL", "Lưu Patient, MedicalRecord và AILog")
    Container(mq, "Message Queue", "RabbitMQ", "Hàng đợi xử lý bất đồng bộ tệp âm thanh STT và nạp PDF")
    Container(redis, "Cache Store", "Redis", "Lưu bộ nhớ đệm phản hồi LLM theo vai trò")
}

Rel(doctor, webapp, "Sử dụng", "HTTPS")
Rel(patient, webapp, "Sử dụng", "HTTPS")
Rel(webapp, apigw, "Gửi yêu cầu API & nhận stream", "HTTPS/REST, SSE")
Rel(apigw, backend, "Chuyển tiếp yêu cầu đã xác thực", "HTTP/REST")
Rel(backend, vdb, "Tìm kiếm vector có pre-filter", "gRPC")
Rel(backend, pg, "Đọc/ghi bệnh án và AILog", "SQL/TCP")
Rel(backend, mq, "Đẩy tác vụ xử lý nền", "AMQP")
Rel(backend, llmgw, "Gửi prompt đã ẩn danh PII", "HTTP/REST, streaming")
Rel(llmgw, redis, "Đọc/ghi cache câu trả lời", "Redis Protocol")

SHOW_LEGEND()
@enduml
```

### Level 3 — Component Diagram (`LLM Serving Gateway`)

```plantuml
@startuml
!include <C4/C4_Component>
title LLM Serving Gateway - Component View (C4 Level 3)

Container(backend, "IMRS Backend", "Python/FastAPI", "Điều phối nghiệp vụ, AccessPolicy, PIIRedactor và truy vấn RAG")
ContainerDb(redis, "Redis", "In-memory Store", "Kho lưu trữ ResponseCache")
Container(primary, "Primary LLM Worker", "vLLM / GPU RTX 4090", "Mô hình LLM chính chạy trên GPU nội bộ")
Container(fallback, "Fallback LLM Worker", "llama.cpp / CPU", "Mô hình nhỏ dự phòng khi LLM chính lỗi")
Container_Ext(prom, "Prometheus", "Monitoring", "Thu thập chỉ số hiệu năng và trạng thái Circuit Breaker")

Container_Boundary(gw, "LLM Serving Gateway") {
    Component(router, "RequestRouter", "Python", "Định tuyến yêu cầu theo loại tác vụ (RAG QA / Tóm tắt)")
    Component(limiter, "RateLimiter", "Token bucket", "Giới hạn tần suất theo người dùng (Bound Queue Sizes)")
    Component(cache, "ResponseCache", "Python + Redis client", "Trả lời lại câu hỏi trùng lặp theo vai trò")
    Component(batcher, "BatchScheduler", "asyncio queue", "Gom lô động theo BATCH_SIZE=4 / MAX_WAIT=50ms")
    Component(breaker, "CircuitBreaker", "Python", "Theo dõi lỗi, chuyển trạng thái Open/Half-Open/Closed")
    Component(metrics, "MetricsExporter", "Prometheus client", "Xuất TTFT, queue depth, fallback rate")
}

Rel(backend, router, "Gửi yêu cầu suy luận", "HTTP/REST, streaming")
Rel(router, limiter, "Kiểm tra hạn mức tần suất", "In-process call")
Rel(limiter, cache, "Chuyển yêu cầu hợp lệ", "In-process call")
Rel(cache, redis, "Tra cứu / lưu phản hồi", "TCP/6379")
Rel(cache, batcher, "Đẩy yêu cầu khi Cache Miss", "Async queue")
Rel(batcher, breaker, "Gửi lô yêu cầu suy luận", "In-process call")
Rel(breaker, primary, "Gọi mô hình chính (Closed/Half-Open)", "HTTP/REST (LAN)")
Rel(breaker, fallback, "Chuyển hướng khi Open (Degraded)", "HTTP/REST (LAN)")
Rel(breaker, metrics, "Cập nhật sự kiện lỗi & fallback", "In-process call")
Rel(batcher, metrics, "Cập nhật kích thước lô & thời gian chờ", "In-process call")
Rel(prom, metrics, "Thu thập metrics định kỳ", "HTTP /metrics")

SHOW_LEGEND()
@enduml
```

### Bảng rà soát sơ đồ C4 do AI sinh

| # | Tiêu chí rà soát | Đạt? | Lỗi AI đã sửa |
| :--- | :--- | :--- | :--- |
| 1 | Mỗi phần tử có tên, loại, công nghệ và trách nhiệm rõ ràng | Có | Bổ sung công nghệ cụ thể cho `Primary LLM Worker` (`vLLM / GPU RTX 4090`) và `Fallback LLM Worker` (`llama.cpp / CPU`), thêm `MetricsExporter`. |
| 2 | Mọi quan hệ có nhãn hành động và giao thức | Có | Bản nháp đầu của AI thiếu giao thức trên các đường `Rel` từ `BatchScheduler` sang `CircuitBreaker` và `Primary/Fallback Worker`; đã bổ sung đầy đủ. |
| 3 | Không có phần tử "ma" do AI tự thêm mà không có lý do | Có | AI tự thêm *"External OpenAI Fallback"* ở Level 2; đã xóa bỏ hoàn toàn vì vi phạm ràng buộc PII (`TC02`/`BC03`). |
| 4 | Tên phần tử nhất quán giữa Level 1, 2, 3 và với Lab 4 | Có | Đổi *"RAG Core"* thành `IMRS Backend` (chứa `QueryOrchestrator`, `PIIRedactor`, `AccessPolicy`), đổi *"Qdrant VectorDB"* thành `Vector Store (Qdrant)` thống nhất với Lab 4. |
| 5 | Đúng cấp độ trừu tượng (không lẫn component vào sơ đồ container) | Có | Ở bản nháp Level 2, AI đưa `PIIRedactor` và `BatchScheduler` thành container riêng; đã gom đúng vào trong `IMRS Backend` và `LLM Serving Gateway`. |
| 6 | Có chú giải (`SHOW_LEGEND()`) và hiển thị không lỗi cú pháp | Có | Bổ sung `SHOW_LEGEND()` cho cả 3 sơ đồ C4-PlantUML và kiểm tra đóng mở ngoặc chuẩn xác. |

---

## Nhiệm vụ 3: Sequence Diagram kịch bản lỗi và Deployment View

### 1. Sequence Diagram kịch bản lỗi (Circuit Breaker: Closed → Open → Fallback → Half-Open → Closed)

```mermaid
sequenceDiagram
    autonumber
    actor Doc as Bác sĩ
    participant Router as RequestRouter
    participant CB as CircuitBreaker
    participant Primary as Primary LLM (RTX 4090)
    participant Fallback as Fallback LLM (CPU)

    Note over CB: Trạng thái ban đầu: CLOSED
    Doc->>Router: Gửi câu hỏi tra cứu phác đồ
    Router->>CB: Chuyển yêu cầu suy luận
    loop Vượt ngưỡng lỗi liên tiếp (timeout > 3s)
        CB->>Primary: HTTP/REST: Gọi LLM chính
        Primary--xCB: Timeout / Connection Refused
    end
    Note over CB: Vượt ngưỡng lỗi -> Chuyển sang trạng thái OPEN

    Doc->>Router: Bác sĩ khác gửi câu hỏi mới
    Router->>CB: Chuyển yêu cầu suy luận
    CB->>Fallback: Chuyển hướng ngay (không gọi Primary)
    Fallback-->>CB: Trả lời từ mô hình nhỏ
    CB-->>Router: Phản hồi kèm cờ status="degraded"
    Router-->>Doc: Hiển thị câu trả lời + cảnh báo "Hệ thống quá tải, đang dùng mô hình dự phòng"

    Note over CB: Hết thời gian chờ Open (cool-down) -> Chuyển sang HALF-OPEN
    Doc->>Router: Yêu cầu thử nghiệm tiếp theo
    Router->>CB: Chuyển yêu cầu suy luận
    CB->>Primary: HTTP/REST: Thử lại 1 yêu cầu (Probe)
    Primary-->>CB: Phản hồi thành công (200 OK)
    Note over CB: Probe thành công -> Khôi phục trạng thái CLOSED
    CB-->>Router: Phản hồi chuẩn (status="normal")
    Router-->>Doc: Hiển thị câu trả lời đầy đủ
```

### 2. Deployment View (Triển khai mạng nội bộ bệnh viện — kế thừa và mở rộng từ Lab 3)

```mermaid
flowchart TB
    Internet(("INTERNET<br/>(Cấm gửi dữ liệu y tế ra ngoài)"))
    subgraph Intranet["MẠNG NỘI BỘ BỆNH VIỆN (PII không rời khỏi vùng này)"]
        direction TB
        FW["Firewall<br/>(egress deny-all)"]
        subgraph WS["Máy trạm bác sĩ (PC trong bệnh viện)"]
            Browser["Web Browser (Webclient)"]
        end

        subgraph AppSrv["Application Server (Linux)"]
            Nginx["API Gateway (Reverse Proxy)"]
            Backend["IMRS Backend (Python / FastAPI)<br/>WebUIController, SpeechInterface, QueryOrchestrator,<br/>RecordParser, AccessPolicy, PIIRedactor,<br/>RelationalDBConnector, VectorDBConnector"]
            Gateway["LLM Serving Gateway<br/>RequestRouter, RateLimiter, ResponseCache,<br/>BatchScheduler, CircuitBreaker, MetricsExporter"]
            Fallback["Fallback LLM Worker (CPU)"]
            MQ["Message Queue (RabbitMQ)"]
        end

        subgraph GPUSrv["GPU Server (1 × NVIDIA RTX 4090 – 24GB VRAM)"]
            Primary["Primary LLM Worker (mô hình chính)"]
            STTWorker["TranscriptionWorker (Python + Whisper STT)"]
            Embed["Embedding Service (mô hình mã nguồn mở)"]
        end

        subgraph DBSrv["Database Server"]
            PG[("PostgreSQL (:5432)<br/>Patient, MedicalRecord, AILog")]
            Qdrant[("Qdrant Vector DB (:6333-6334)<br/>5.000 PDF + Payload Index")]
            Redis[("Redis (:6379)<br/>ResponseCache")]
        end
    end

    FW -.->|"CHẶN mọi kết nối ra ngoài"| Internet
    Browser -->|"HTTPS :443 (TLS)"| Nginx
    Nginx -->|"HTTP/REST :8000"| Backend
    Backend -->|"HTTP/REST, streaming"| Gateway
    Backend -->|"HTTP nội bộ"| Embed
    Backend -->|"gRPC/HTTP :6333-6334"| Qdrant
    Backend -->|"SQL/TCP :5432"| PG
    Backend -.->|"AMQP :5672"| MQ
    MQ -.->|"AMQP :5672"| STTWorker
    STTWorker -->|"SQL/TCP :5432"| PG
    Gateway -->|"HTTP/REST streaming (LAN)"| Primary
    Gateway -.->|"HTTP nội bộ (khi Primary lỗi)"| Fallback
    Gateway -->|"TCP :6379 (LAN)"| Redis
```

**Giải thích đáp ứng ràng buộc PII (`TC02`/`BC03`):**
Kế thừa sơ đồ triển khai từ Lab 3, toàn bộ các nút (`Máy trạm bác sĩ`, `Application Server (Linux)`, `GPU Server`, `Database Server`) đều nằm bên trong `MẠNG NỘI BỘ BỆNH VIỆN` được bảo vệ bởi `Firewall (egress deny-all)`. Mọi kết nối ra `INTERNET` bị chặn hoàn toàn; `LLM Serving Gateway` chỉ định tuyến suy luận tới `Primary LLM Worker` (RTX 4090) hoặc `Fallback LLM Worker` (CPU) trong mạng LAN, đảm bảo 100% dữ liệu bệnh án và câu hỏi không rời khỏi bệnh viện.

---

## Nhiệm vụ 4: Ước lượng năng lực và phân tích đánh đổi Latency – Throughput

Tệp bảng tính có công thức Excel: **[capacity_estimation.xlsx](./capacity_estimation.xlsx)**

### 1. Kết quả ước lượng theo giả định Lab 5

- **Tải đến giờ cao điểm:** `100 bác sĩ / 30 giây = 3.3333 req/s`
- **MAX_WAIT_TIME:** `50 ms = 0.05 s`

| Kích thước lô (Batch Size) | Thời gian GPU xử lý lô (s) | Tải đến (req/s) | Thông lượng tối đa (req/s) | Hệ số sử dụng GPU ($\rho$) | Độ trễ tối đa ước tính (s) | Kết luận |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | `0.4` | `3.3333` | `2.5000` | **133.33% (> 1.0)** | Không ổn định ($\to \infty$) | **Không đáp ứng được tải** |
| **4** | `0.6` | `3.3333` | `6.6667` | **50.00%** | `0.05 + 0.60 = 0.650 s` | **Phù hợp nhất** |
| **8** | `0.9` | `3.3333` | `8.8889` | **37.50%** | `0.05 + 0.90 = 0.950 s` | Đáp ứng tải nhưng độ trễ cao hơn |

### 2. Kiểm chứng tính toán bằng tay (2 cấu hình)

- **Dòng Lô = 1:**
  - Thông lượng tối đa = $\frac{1}{0.4} = 2.50\text{ req/s}$.
  - Hệ số sử dụng $\rho = \frac{3.3333}{2.50} = 1.3333 > 1$. Theo lý thuyết hàng đợi M/M/1 (hoặc M/D/1), khi $\rho \ge 1$, tốc độ đến lớn hơn tốc độ phục vụ nên hàng đợi tăng vô hạn và hệ thống sẽ quá tải/sập.
- **Dòng Lô = 4:**
  - Thông lượng tối đa = $\frac{4}{0.6} = 6.6667\text{ req/s}$.
  - Hệ số sử dụng $\rho = \frac{3.3333}{6.6667} = 0.5000 = 50.00\% < 1$. Hệ thống ổn định, còn dư 50% biên độ an toàn cho các đợt tăng tải đột biến (burst). Độ trễ suy luận cộng thời gian chờ gom lô tối đa là $0.05 + 0.60 = 0.65\text{ s}$, nằm rất xa dưới ngưỡng `TTFT <= 3s` của `QA01`.

### 3. Phân tích Sensitivity Point & Trade-off Point (`MAX_WAIT_TIME`)

- **Phân tích Sensitivity Point `MAX_WAIT_TIME`:**
  - **Nếu tăng `MAX_WAIT_TIME` lên `500 ms` (`0.5 s`):** Hệ thống có nhiều thời gian hơn để gom đủ lô lớn (ví dụ luôn đầy lô 4 hoặc 8 ngay cả khi tải thấp), giúp tối đa hóa thông lượng (Throughput) trên GPU. Tuy nhiên, mỗi yêu cầu phải chờ thêm tối đa `0.5 s` trước khi bắt đầu chạy GPU, làm tăng tổng độ trễ (Latency) lên `0.5 + 0.6 = 1.1 s` (với lô 4) hoặc `0.5 + 0.9 = 1.4 s` (với lô 8), ảnh hưởng cảm nhận phản hồi tức thì của bác sĩ.
  - **Nếu giảm `MAX_WAIT_TIME` xuống `1 ms` (`0.001 s`):** Ở tải `3.33 req/s` (trung bình cứ `300 ms` mới có 1 yêu cầu đến), cửa sổ `1 ms` quá ngắn nên hầu hết các lô chỉ gom được **1 yêu cầu**. Khi đó, hệ thống thực tế rơi về chế độ **Lô = 1** với thông lượng tối đa chỉ `2.50 req/s` (`< 3.33 req/s`), khiến $\rho > 1$ và làm hàng đợi sụp đổ ở giờ cao điểm.
- **Kết luận về Trade-off Point:** `MAX_WAIT_TIME` chính là một **Trade-off Point** điển hình giữa hai khía cạnh của thuộc tính Performance: **Độ trễ đơn lẻ (Latency)** và **Thông lượng hệ thống (Throughput) / Chi phí phần cứng** (khả năng phục vụ 100 bác sĩ trên duy nhất 1 GPU RTX 4090 theo `TC01`). Chọn `BATCH_SIZE = 4` và `MAX_WAIT_TIME = 50 ms` đạt điểm cân bằng tối ưu cho IMRS (chi tiết tại [ADR-0003](../adr/0003-cau-hinh-dynamic-batching.md)).

### 4. Mở rộng tùy chọn: Mô phỏng `asyncio` trên Python

Xem mã nguồn mô phỏng: **[batching_sim.py](./batching_sim.py)** (so sánh độ trễ trung bình khi thay đổi kích thước lô `1, 4, 8` bằng thư viện chuẩn `asyncio`).
