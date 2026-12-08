# Hồ sơ Kiến trúc Phần mềm (SAD) — Intelligent Medical Record System (IMRS)

> **Chuẩn tài liệu:** arc42 | **Phạm vi:** Tích hợp Lab 1–7 | **Trạng thái:** Đã kiểm chứng & truy vết nguồn

---

## Tóm tắt Điều hành (Executive Summary — Dành cho Ban Giám đốc Bệnh viện)

### 1. Mục tiêu và Lợi ích mang lại

Hệ thống **Bệnh án Thông minh (IMRS)** giúp đội ngũ bác sĩ số hóa nhanh bệnh án giấy/ảnh chụp, chuyển đổi ghi âm lời dặn thành văn bản, và tra cứu tức thì **5.000 tài liệu phác đồ điều trị nội bộ** kèm trích dẫn nguồn rõ ràng. Ở giai đoạn mở rộng, hệ thống bổ sung trợ lý hỗ trợ tóm tắt hồ sơ, kiểm tra tương tác thuốc và đề xuất lịch tái khám, giúp giảm thời gian tác vụ hành chính cho bác sĩ và hạn chế sai sót chuyên môn.

### 2. An toàn Dữ liệu và Tuân thủ Pháp lý

Toàn bộ dữ liệu bệnh nhân và kho phác đồ được vận hành **100% trên cụm máy chủ nội bộ của bệnh viện**, tuyệt đối không gửi dữ liệu ra ngoài Internet. Hệ thống áp dụng cơ chế phân quyền nghiêm ngặt (tài liệu chuyên môn chỉ hiển thị cho bác sĩ; tài liệu hướng dẫn mới hiển thị cho bệnh nhân), tự động che thông tin định danh cá nhân trước khi AI xử lý, và **mọi thao tác ghi lịch hay thay đổi hồ sơ đều bắt buộc có bác sĩ xác nhận**.

### 3. Rủi ro Chính và Biện pháp Kiểm soát

| Rủi ro chính | Biện pháp kiểm soát |
| :--- | :--- |
| Quá tải giờ cao điểm (100 bác sĩ truy cập cùng lúc) | Áp dụng kỹ thuật gom lô xử lý thông minh và bộ nhớ đệm câu hỏi lặp lại, đảm bảo thời gian phản hồi đầu tiên `<= 3 giây`. |
| Gián đoạn dịch vụ AI chính | Hệ thống tự động chuyển sang mô hình dự phòng trong `< 3 giây` và thông báo rõ cho bác sĩ. |
| AI hiểu nhầm hoặc bị thao túng từ văn bản tài liệu | Giới hạn số bước xử lý của AI, cô lập công cụ tính toán trong môi trường an toàn và yêu cầu bác sĩ duyệt mọi thay đổi dữ liệu. |

### 4. Ngân sách và Tiến độ

Kiến trúc được thiết kế để tận dụng tối đa **1 máy chủ GPU RTX 4090 sẵn có** và các công cụ mã nguồn mở triển khai nội bộ, không phát sinh chi phí thuê bao dịch vụ AI đám mây hàng tháng. Giải pháp hoàn toàn phù hợp với **ngân sách tối đa 15.000 USD** và lộ trình **hoàn thành, kiểm thử lâm sàng trong 4 tháng**.

<!-- SV sửa: Điều chỉnh văn phong từ bản nháp kỹ thuật của AI (nhiều thuật ngữ như Qdrant HNSW, Dynamic Batching, Docker cgroups) sang ngôn ngữ quản trị dễ hiểu cho Ban Giám đốc, giữ nguyên chính xác 15.000 USD và 4 tháng từ Lab 1. -->

**Nhận xét so sánh 2 đối tượng đọc (Kỹ thuật vs Ban Giám đốc):** Khi viết cho kiến trúc sư/kỹ sư, AI dùng câu ngắn gắn với tên thành phần (`BatchScheduler`, `CircuitBreaker`, `Qdrant`), chỉ số kỹ thuật (`TTFT <= 3s`, `rho = 50%`) và cơ chế thực thi. Khi viết cho Ban Giám đốc, AI chuyển sang nhấn mạnh giá trị nghiệp vụ (giảm thời gian hành chính, an toàn người bệnh), tuân thủ pháp lý dữ liệu y tế và tính khả thi về chi phí/tiến độ (`15.000 USD / 4 tháng`).

---

## Ma trận Truy vết Kiến trúc (ASR → ADR → Thành phần → Sơ đồ)

| ASR (Lab 1) | Quyết định kiến trúc (ADR) | Thành phần hiện thực chính | Sơ đồ minh họa |
| :--- | :--- | :--- | :--- |
| **QA01** *(Performance: 100 kết nối, truy xuất `< 2s`, TTFT `<= 3s`)* | [ADR-0001](../adr/0001-chon-vector-store.md), [ADR-0003](../adr/0003-cau-hinh-dynamic-batching.md), [ADR-0004](../adr/0004-guardrails-cho-he-da-tac-nhan.md) | `VectorDBConnector` (`Qdrant`), `ResponseCache` (`Redis`), `BatchScheduler` (`BATCH_SIZE=4`, `MAX_WAIT=50ms`), `Execution Governor` | Mục 5 (C4 L2, L3), Mục 6 (RAG Sequence) |
| **QA02** *(Security: `0%` rò rỉ PII, phát hiện/chặn `< 1s`, log `100%`)* | [ADR-0001](../adr/0001-chon-vector-store.md), [ADR-0002](../adr/0002-co-che-phan-quyen-truy-xuat.md), [ADR-0004](../adr/0004-guardrails-cho-he-da-tac-nhan.md) | `AccessPolicy` (Server-side AuthZ), `PIIRedactor`, `AuditLogger` (`AILog`), Docker Sandbox (`CodeExecutionTool`), Redis Namespace | Mục 6 (RAG Sequence), Mục 7 (Deployment), Mục 8 (Guardrails) |
| **QA03** *(Availability: phát hiện lỗi `< 3s`, chuyển backup `< 3s`)* | [ADR-0003](../adr/0003-cau-hinh-dynamic-batching.md), [ADR-0004](../adr/0004-guardrails-cho-he-da-tac-nhan.md) | `CircuitBreaker` (Closed/Open/Half-Open), `Fallback LLM Worker` (CPU), `Execution Governor` | Mục 5 (C4 L3), Mục 6 (Circuit Breaker Sequence) |

---

## 1. Introduction and Goals

<!-- SV sửa: Đối chiếu toàn bộ mục tiêu và chỉ số ASR với LeThiYenNu_3779.docx (Lab 1), loại bỏ các con số do AI tự ước lượng thêm. -->

### 1.1 Requirements Overview

IMRS hỗ trợ hai nhóm người dùng chính (**Bác sĩ** và **Bệnh nhân**) với các năng lực cốt lõi:
- **UC01 (Lab 1):** Tải lên bệnh án (PDF, ảnh đơn thuốc) và tệp âm thanh lời dặn (Lab 3), tự động ẩn danh PII và trích xuất thực thể y khoa (NER).
- **UC02 (Lab 1 & Lab 4):** Tra cứu phác đồ điều trị trên kho **5.000 tài liệu PDF nội bộ** qua kiến trúc RAG có phân quyền (`doctor` vs `patient`) và trả lời kèm trích dẫn nguồn.
- **Tóm tắt & Trợ lý hành chính đa tác nhân (Lab 5 & Lab 6):** Tóm tắt bệnh án, kiểm tra tương tác thuốc, phân tích chỉ số xét nghiệm và đề xuất lịch tái khám (CAAN) dưới sự xác nhận của bác sĩ.

### 1.2 Quality Goals (Top 3 ASRs từ Lab 1)

| Ưu tiên | Thuộc tính | Mã ASR | Mục tiêu định lượng |
| :---: | :--- | :--- | :--- |
| 1 | **Security** | `QA02` | `0%` rò rỉ PII/dữ liệu ngoài quyền; phát hiện & ngăn chặn `< 1 giây`; ghi nhật ký bảo mật `100%`. |
| 2 | **Performance** | `QA01` | Ở cao điểm `100` kết nối đồng thời: truy xuất `< 2 giây`; TTFT `<= 3 giây`; không sập hay trễ quá `5 giây`. |
| 3 | **Availability** | `QA03` | Phát hiện mất kết nối LLM nội bộ `< 3 giây` và chuyển sang mô hình dự phòng ngoại tuyến `< 3 giây`. |

---

## 2. Constraints

| Mã | Loại | Ràng buộc (Truy vết từ Lab 1) |
| :--- | :--- | :--- |
| **TC01** | Kỹ thuật | Triển khai trên cụm máy chủ nội bộ bệnh viện có sẵn **1 GPU NVIDIA RTX 4090 (24GB VRAM)**. |
| **TC02** | Kỹ thuật | Dữ liệu y tế của bệnh nhân tuyệt đối không được gửi ra ngoài mạng Internet của bệnh viện (luật an toàn dữ liệu PII). |
| **BC01** | Kinh doanh | Tổng ngân sách dự án tối đa **15.000 USD**. |
| **BC02** | Kinh doanh | Hoàn thành và kiểm thử lâm sàng trong vòng **4 tháng**. |
| **BC03** | Kinh doanh | Dữ liệu bệnh nhân chỉ sử dụng nội bộ, không gửi ra ngoài mạng bệnh viện. |

---

## 3. Context and Scope

Hệ thống IMRS tương tác với **Bác sĩ**, **Bệnh nhân** và **Hệ thống HIS Bệnh viện** hoàn toàn trong mạng nội bộ *(xem **Hình 1**; mã PlantUML tương ứng tại **Phụ lục A**)*.

**Hình 1: Sơ đồ ngữ cảnh và phạm vi hệ thống IMRS**

```mermaid
flowchart LR
    Doc["Bác sĩ"] -->|"HTTPS (LAN): Tải bệnh án, hỏi phác đồ, duyệt lịch"| IMRS["Hệ thống IMRS"]
    Pat["Bệnh nhân"] -->|"HTTPS (LAN): Tra cứu hướng dẫn"| IMRS
    IMRS <-->|"HL7/REST (LAN): Đồng bộ lịch khám & hồ sơ"| HIS["Hệ thống HIS Bệnh viện"]
```

*(Chi tiết sơ đồ C4 Level 1 bằng PlantUML xem tại [LAB5_C4_SERVING.md](../lab5/LAB5_C4_SERVING.md)).*

---

## 4. Solution Strategy

Chiến lược kiến trúc tổng thể của IMRS kết hợp 4 trụ cột từ Lab 4–6:
1. **Kiến trúc phân lớp & bất đồng bộ (Lab 2–3):** Tách biệt `Presentation` – `Business Logic` – `Persistence` – `Database`; dùng `RabbitMQ` xử lý bất đồng bộ tác vụ STT và nạp PDF.
2. **RAG nội bộ có phân quyền chặt chẽ (Lab 4):** Lưu vector tại `Qdrant` tự triển khai nội bộ, dùng `EmbeddingService` đa ngôn ngữ nội bộ, lọc quyền theo `Pre-filter` với vai trò xác thực từ `AccessPolicy` phía server và che PII qua `PIIRedactor` trước khi gọi LLM.
3. **Phục vụ LLM tối ưu trên 1 GPU (Lab 5):** Dùng `LLM Serving Gateway` với `ResponseCache` (Redis), `RateLimiter`, `BatchScheduler` (`BATCH_SIZE=4`, `MAX_WAIT=50ms` đạt $\rho = 50\%$) và `CircuitBreaker` chuyển sang `Fallback LLM Worker` (CPU).
4. **Hệ đa tác nhân có Guardrails tầng hạ tầng (Lab 6):** Bọc `OrchestratorAgent` bằng `Execution Governor`, cô lập `CodeExecutionTool` trong Docker Sandbox, bắt buộc `Human-in-the-loop` cho thao tác ghi và cô lập khóa Redis theo phiên/bệnh nhân.

---

## 5. Building Block View

### Level 2 — Container & Static Structure Overview (Kế thừa Lab 2 & Lab 5)

Các container và thành phần chính trong ranh giới mạng nội bộ bệnh viện:
- **`Web Application` (`Webclient`)** & **`API Gateway`** (`Reverse Proxy`, `HTTPS :443` / `HTTP :8000`).
- **`IMRS Backend`** (`Python/FastAPI`): kế thừa cấu trúc Layered View & MVC của Lab 2 gồm `WebUIController`, `SpeechInterface`, `QueryOrchestrator`, `RecordParser` (hiện thực `IRecordParser`, xử lý `PatientRecord`, `MedicalEntities`, `MedicalEntity`, `ParseStatus`), `PIIRedactor`, `RelationalDBConnector`, `VectorDBConnector`; bổ sung `AccessPolicy` (Lab 4) và phân hệ đa tác nhân `CAAN` (`Execution Governor`, `OrchestratorAgent`, `SummaryAgent`, `DrugInteractionAgent`, `SchedulingAgent`, `DataAnalysisAgent` - Lab 6).
- **`LLM Serving Gateway`** (`Python/Asyncio`): `RequestRouter`, `RateLimiter`, `ResponseCache`, `BatchScheduler`, `CircuitBreaker`, `MetricsExporter`.
- **Tầng dữ liệu & hạ tầng:** `Primary LLM Worker` (RTX 4090), `Fallback LLM Worker` (CPU), `TranscriptionWorker` (Python + Whisper STT), `Embedding Service`, `Qdrant` (`:6333-6334`), `PostgreSQL` (`:5432` - `Patient`, `MedicalRecord`, `AILog`), `Message Queue (RabbitMQ)` (`:5672`, kèm `Dead-Letter Queue (DLQ)`), `Redis` (`:6379`), `CodeExecutionTool Sandbox` (Docker).

<!-- SV sửa: Thống nhất tên RecordParser (IRecordParser), VectorDBConnector, RelationalDBConnector, QueryOrchestrator, PIIRedactor, TranscriptionWorker và DLQ từ Lab 2–3 sang Lab 4–7. -->

*(Mã nguồn C4-PlantUML Level 2 và Level 3 đầy đủ xem tại [LAB5_C4_SERVING.md](../lab5/LAB5_C4_SERVING.md)).*

---

## 6. Runtime View

Các kịch bản runtime trọng yếu đã được mô hình hóa bằng Sequence Diagram:
1. **Xử lý âm thanh bất đồng bộ (Lab 3):** `Webclient` → `API Gateway` (`202 Accepted`) → `Audio Queue (RabbitMQ)` → `TranscriptionWorker (Whisper STT)` → `PostgreSQL` (kèm nhánh `DLQ` khi hết lượt retry).
2. **Truy vấn RAG có lọc quyền & trích dẫn (Lab 4):** `AccessPolicy` → `QueryOrchestrator` → `ResponseCache` → `EmbeddingService` → `VectorDBConnector (Qdrant Pre-filter)` → `PIIRedactor` → `PromptBuilder` → `LLM nội bộ` → `AuditLogger` (kèm nhánh `alt` khi không tìm thấy tài liệu).
3. **Kịch bản lỗi Circuit Breaker (Lab 5):** `Primary LLM` timeout → `CircuitBreaker (Open)` → `Fallback LLM (degraded)` → `Half-Open Probe` → `Closed`.

---

## 7. Deployment View

Kế thừa sơ đồ triển khai của Lab 3, toàn bộ hệ thống nằm trong **`MẠNG NỘI BỘ BỆNH VIỆN`** có **`Firewall (egress deny-all)`** chặn mọi kết nối ra `INTERNET`:
- **`Máy trạm bác sĩ (PC trong bệnh viện)`:** `Web Browser (Webclient)`.
- **`Application Server (Linux)`:** `API Gateway`, `IMRS Backend`, `LLM Serving Gateway`, `Fallback LLM Worker (CPU)`, `Message Queue (RabbitMQ)`, `CodeExecutionTool Sandbox` (Docker).
- **`GPU Server (1 × NVIDIA RTX 4090 – 24GB VRAM)`:** `Primary LLM Worker`, `TranscriptionWorker (Whisper STT)`, `Embedding Service`.
- **`Database Server`:** `PostgreSQL (:5432)`, `Qdrant (:6333-6334)`, `Redis (:6379)`.

---

## 8. Crosscutting Concepts

### 8.1 Bảo mật PII & Guardrails Đa tác nhân (Lab 4 & Lab 6)

- **Chống rò rỉ PII:** `AccessPolicy` xác thực JWT phía server; `PIIRedactor` ẩn danh trước khi gọi LLM; `Qdrant` thực thi `Pre-filter` theo `allowed_role`.
- **Guardrails tầng hạ tầng:** `Execution Governor` (`MAX_GOVERNOR_LOOPS=5`, `TOKEN_BUDGET=8192`, `TOTAL_TIMEOUT=20s`), Docker Sandbox cho `CodeExecutionTool` (`--user sandbox`, `--network none`, `--memory=256m --cpus=0.5`, `--read-only`, `--pids-limit=64`), `Human-in-the-loop` cho mọi thao tác ghi, Redis namespace `patient:<pid>:session:<sid>:task:<tid>`, và `AuditLogger` ghi 100% lời gọi công cụ.

### 8.2 Khung nhìn vận hành LLMOps (Lab 7)

#### Hình 2: Vòng đời vận hành LLMOps khép kín

*(Mã nguồn PlantUML tương ứng cho **Hình 2** được đặt tại **Phụ lục B** cuối tài liệu).*

```mermaid
flowchart LR
    A["Thay đổi mô hình / prompt / chỉ mục RAG"] --> B["Đăng ký phiên bản<br/>MLflow Model Registry & Git Prompt"]
    B --> C["Đánh giá offline<br/>Bộ câu hỏi chuẩn (Golden Set)"]
    C -->|"Đạt ngưỡng & Người phê duyệt ký"| D["Triển khai dần (Canary)<br/>10% lưu lượng nội bộ"]
    C -->|"Không đạt ngưỡng"| A
    D --> E["Giám sát runtime<br/>TTFT, p95, fallback rate, phản hồi bác sĩ"]
    E -->|"Ghi Audit Log"| AL[("AuditLogger / AILog")]
    E --> F{"Phát hiện Data Drift<br/>hoặc suy giảm chất lượng?"}
    F -->|"Có -> Rollback tức thì về bản ổn định"| RB["Rollback Registry & Thông báo"]
    RB --> A
    F -->|"Không"| E
```

<!-- SV sửa: Bổ sung AuditLogger, cổng Người phê duyệt trước Canary và nhánh Rollback tức thì vào sơ đồ LLMOps theo yêu cầu Lab 7. -->

1. **Quản lý phiên bản Mô hình, Prompt & Rollback:**
   - **Mô hình (LLM & Embedding):** Đăng ký trong **MLflow Model Registry** nội bộ với các trạng thái `Staging` → `Production` → `Archived`, gắn thẻ phiên bản (ví dụ `v1.2.0-qwen-med`).
   - **Prompt & Cấu hình RAG:** Lưu thành tệp cấu hình trong kho **Git** (`prompts/rag_system_v2.yaml`), gắn Git tag cùng phiên bản ứng dụng.
   - **Cơ chế Rollback:** Khi phát hiện suy giảm chất lượng hoặc lỗi ở bản Canary, người vận hành chuyển con trỏ alias `Production` trên MLflow/Git về phiên bản ổn định trước đó và khởi động lại worker/reload prompt trong `< 1 phút`.
2. **Bộ câu hỏi chuẩn (Golden Set) & Tiêu chí cho phép triển khai:**
   - Golden Set gồm tối thiểu **100 câu hỏi lâm sàng giả lập** (không chứa PII thật) chia theo 2 vai trò (`doctor`, `patient`) và nhóm câu hỏi ngoài phạm vi (out-of-scope).
   - **Ngưỡng đạt (Deployment Gate):** Tỷ lệ câu trả lời có trích dẫn đúng nguồn `>= 90%`; tỷ lệ từ chối đúng câu hỏi ngoài phạm vi `>= 95%`; `0%` vi phạm phân quyền `allowed_role`; và người phụ trách chuyên môn/kỹ thuật phê duyệt trước khi Canary.
3. **Chỉ số Telemetry giám sát Runtime & Ngưỡng cảnh báo:**

| Chỉ số Telemetry | Ngưỡng bình thường | Ngưỡng cảnh báo (Alert) | Nguồn thu thập |
| :--- | :--- | :--- | :--- |
| **TTFT** | `<= 3.0 giây` (`QA01`) | `> 2.5 giây` (Cảnh báo sớm) / `> 3.0 giây` (Critical) | `MetricsExporter` |
| **Độ trễ p95 toàn trình** | `<= 4.5 giây` | `> 5.0 giây` liên tục trong 5 phút | `MetricsExporter` |
| **Tỷ lệ Fallback (`degraded`)** | `< 1%` | `> 5%` trong 10 phút | `CircuitBreaker` |
| **Số bước lặp TB của Agent** | `2.0 – 3.0` bước | `> 4.0` bước hoặc tỷ lệ `FAILED` do Governor `> 2%` | `Execution Governor` |
| **Tỷ lệ phản hồi tiêu cực (Thumbs Down)** | `< 5%` | `> 10%` trong ngày | Giao diện bác sĩ → `AILog` |

4. **Phát hiện trôi lệch dữ liệu (Data Drift) & Hành động khắc phục:**
   - Hằng tuần, hệ thống trích xuất phân phối độ dài câu hỏi (số từ) và phân phối nhóm chủ đề (embedding cluster) từ `AILog` ở giai đoạn hiện tại để so sánh với tập tham chiếu bằng **kiểm định Kolmogorov–Smirnov (K-S)** *(xem script minh họa [ks_drift_demo.py](./ks_drift_demo.py))*.
   - Nếu `p-value < 0.05` (phát hiện Data Drift có ý nghĩa thống kê): (1) Cập nhật lại kích thước chunk hoặc bổ sung phác đồ mới vào chỉ mục `Qdrant`; (2) Tinh chỉnh `PromptBuilder` và bổ sung mẫu vào Golden Set; (3) Chạy đánh giá lại mô hình trước khi phát hành bản cập nhật.

---

## 9. Architecture Decisions

| ADR | Tiêu đề | Trạng thái |
| :--- | :--- | :--- |
| [ADR-0001](../adr/0001-chon-vector-store.md) | Chọn kho lưu trữ vector cho phân hệ RAG (`Qdrant On-premise`) | Accepted |
| [ADR-0002](../adr/0002-co-che-phan-quyen-truy-xuat.md) | Cơ chế phân quyền truy xuất trong phân hệ RAG (`Pre-filter + AccessPolicy`) | Accepted |
| [ADR-0003](../adr/0003-cau-hinh-dynamic-batching.md) | Cấu hình Dynamic Batching cho LLM Serving Gateway (`BATCH_SIZE=4, MAX_WAIT=50ms`) | Accepted |
| [ADR-0004](../adr/0004-guardrails-cho-he-da-tac-nhan.md) | Thiết kế Guardrails tầng hạ tầng & điều phối cho hệ đa tác nhân CAAN | Accepted |

---

## 10. Quality Requirements

Tổng hợp từ 3 ASR cốt lõi của Lab 1 (`QA01`, `QA02`, `QA03`) và 8 kịch bản trong Utility Tree của Lab 6 (`S1`–`S8`), trong đó 4 kịch bản `(H, H)` đã được đánh giá chi tiết theo phương pháp ATAM rút gọn tại [LAB6_EVALUATION_REPORT.md](../lab6/LAB6_EVALUATION_REPORT.md).

---

## 11. Risks and Technical Debt

| Mã | Rủi ro / Nợ kỹ thuật | Mức độ | Hướng xử lý |
| :--- | :--- | :---: | :--- |
| **Theme 1** | Thực thi & điều phối không kiểm soát (vòng lặp vô hạn trên 1 RTX 4090, RCE `CodeExecutionTool`) | High | Đã xử lý bằng `Execution Governor` và Docker Sandbox ([ADR-0004](../adr/0004-guardrails-cho-he-da-tac-nhan.md)). |
| **Theme 2** | Lạm dụng quyền & rò rỉ PII đa tác nhân (*Indirect Prompt Injection*, Redis `task:<id>`) | High | Cô lập Redis namespace, `AccessPolicy` server-side, `PIIRedactor`, đánh dấu dữ liệu RAG untrusted. |
| **Theme 3** | Tác động ghi thiếu kiểm duyệt (`SchedulingAgent`) & thiếu audit log | High | Bắt buộc *Human-in-the-loop* và `AuditLogger` ghi 100% tool call. |
| **TD-01** | Rủi ro lệch dữ liệu (Stale Vectors) giữa PostgreSQL và Qdrant khi cập nhật phác đồ | Medium | Lên lịch re-index và đối soát định kỳ giữa `RecordParser` và `Qdrant`. |
| **TD-02** | Chưa có benchmark thực nghiệm cho mô hình Embedding tiếng Việt trên dữ liệu bệnh án thật | Medium | Thực hiện đánh giá trên Golden Set trong giai đoạn kiểm thử lâm sàng (4 tháng). |

---

## 12. Glossary

| Thuật ngữ | Định nghĩa thống nhất trong dự án IMRS |
| :--- | :--- |
| **IMRS** | *Intelligent Medical Record System* — Hệ thống Bệnh án Thông minh. |
| **CAAN** | *Clinical Assistant Agent Network* — Phân hệ trợ lý hành chính lâm sàng đa tác nhân. |
| **ASR** | *Architecturally Significant Requirement* — Yêu cầu có ý nghĩa kiến trúc (Lab 1). |
| **ADR** | *Architecture Decision Record* — Hồ sơ ghi quyết định kiến trúc theo mẫu Michael Nygard. |
| **RAG** | *Retrieval-Augmented Generation* — Kiến trúc truy xuất tri thức kết hợp sinh câu trả lời. |
| **TTFT** | *Time To First Token* — Thời gian từ lúc gửi yêu cầu đến khi bắt đầu stream token đầu tiên. |
| **Pre-filter** | Lọc metadata (`allowed_role`) ngay trong truy vấn chỉ mục vector của Qdrant. |
| **Dynamic Batching** | Gom nhiều yêu cầu đơn lẻ trong cửa sổ `MAX_WAIT_TIME` thành một lô (`BATCH_SIZE`) để GPU xử lý cùng lúc. |
| **Execution Governor** | Thành phần điều phối xác định giới hạn số bước lặp, ngân sách token và timeout của agent. |
| **PII** | *Personally Identifiable Information* — Thông tin định danh cá nhân bệnh nhân cần bảo vệ theo `TC02`/`BC03`. |
| **Data Drift** | Sự thay đổi phân phối dữ liệu đầu vào thực tế so với tập tham chiếu, phát hiện bằng kiểm định K-S. |

---

## Phụ lục: Mã nguồn PlantUML tương ứng từng hình

> Bạn có thể dán từng đoạn mã dưới đây vào máy chủ PlantUML trực tuyến hoặc `kroki.io` để kết xuất ảnh PNG/SVG.

### Phụ lục A — Mã PlantUML tạo **Hình 1 (Context & Scope)**

```plantuml
@startuml
title IMRS - Context and Scope
left to right direction
skinparam shadowing false

actor "Bác sĩ" as Doc
actor "Bệnh nhân" as Pat
rectangle "Hệ thống IMRS\n(Mạng nội bộ bệnh viện)" as IMRS
rectangle "Hệ thống HIS Bệnh viện" as HIS

Doc --> IMRS : HTTPS (LAN): Tải bệnh án,\nhỏi phác đồ, duyệt lịch
Pat --> IMRS : HTTPS (LAN): Tra cứu hướng dẫn
IMRS <--> HIS : HL7/REST (LAN): Đồng bộ\nlịch khám & hồ sơ
@enduml
```

### Phụ lục B — Mã PlantUML tạo **Hình 2 (Vòng đời vận hành LLMOps khép kín)**

```plantuml
@startuml
title IMRS - Vòng đời vận hành LLMOps khép kín
left to right direction
skinparam shadowing false

rectangle "Thay đổi mô hình /\nprompt / chỉ mục RAG" as A
rectangle "Đăng ký phiên bản\nMLflow Model Registry & Git Prompt" as B
rectangle "Đánh giá offline\nBộ câu hỏi chuẩn (Golden Set)" as C
rectangle "Triển khai dần (Canary)\n10% lưu lượng nội bộ" as D
rectangle "Giám sát runtime\nTTFT, p95, fallback rate,\nphản hồi bác sĩ" as E
database "AuditLogger / AILog" as AL
diamond "Phát hiện Data Drift\nhoặc suy giảm chất lượng?" as F
rectangle "Rollback Registry\n& Thông báo" as RB

A --> B
B --> C
C --> D : Đạt ngưỡng &\nNgười phê duyệt ký
C --> A : Không đạt ngưỡng
D --> E
E --> AL : Ghi Audit Log
E --> F
F --> RB : Có -> Rollback tức thì
RB --> A
F --> E : Không
@enduml
```
