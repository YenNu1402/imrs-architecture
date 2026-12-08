# Nhật ký sử dụng AI (`AI_LOG.md`) — Lab 4 đến Lab 7

> Ghi lại toàn bộ tương tác AI có ảnh hưởng đến sản phẩm kiến trúc IMRS, kèm đánh giá phản biện và dấu vết chỉnh sửa của sinh viên.

## Phần 1: Bảng Nhật ký Tương tác AI

### Lab 4: Thiết kế phân hệ RAG & ADR (5 mục)

| # | Công cụ | Mục đích | Prompt (tóm tắt) | Kết quả AI | Đánh giá của SV | Chỉnh sửa |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Chatbot AI | Phân tích Architectural Drivers cho phân hệ RAG | Vai trò kiến trúc sư + `context-pack.md` + yêu cầu liệt kê drivers chia 3 nhóm gắn với Lab 1. | Bảng 10 drivers gồm FR01–FR05, QA01–QA03, QA06, BC01. | AI giữ đúng số liệu Lab 1 nhưng bỏ sót driver `PIIRedactor` và `Modifiability` cho mô hình embedding. | Sửa mô tả `QA02` gắn với phân quyền Lab 4; bổ sung `QA04` (`PIIRedactor`) và `QA05` (`Modifiability`). |
| 2 | Chatbot AI | So sánh phương án D1, D2, D3 | Lập bảng so sánh Vector DB, Embedding, Phân quyền theo 6 tiêu chí gắn ASR Lab 1. | Bảng so sánh chi tiết và đề xuất Qdrant On-premise, Local Embedding, Pre-filter. | AI nhận diện đúng Managed Cloud vi phạm PII, nhưng chưa nhấn mạnh xác thực `role` phía server ở D3. | Đối chiếu tài liệu Qdrant & README pgvector; bổ sung bắt buộc `AccessPolicy` phía server. |
| 3 | Chatbot AI | Kiểm chứng kỹ thuật Pre-filter vs Post-filter | Giải thích cơ chế lọc index của Qdrant và pgvector. | Giải thích khác biệt lọc trước khi duyệt đồ thị và lọc sau top-k. | Chính xác khi đối chiếu mục *Filtering* trong tài liệu Qdrant và *Iterative Index Scans* của pgvector. | Viết lại bằng lời văn của SV, gắn với chiến thuật *Authorize Actors*. |
| 4 | Chatbot AI | Sinh sơ đồ luồng RAG & Sequence Diagram | Hoàn thiện sơ đồ Mermaid và vẽ Sequence Diagram truy vấn có lọc quyền, trích dẫn. | Sinh sơ đồ luồng RAG và sơ đồ tuần tự. | Bản nháp đầu thiếu `AccessPolicy` phía server, dùng tên `DocumentParser` lệch Lab 2 và thiếu nhánh không tìm thấy tài liệu. | Đổi tên `RecordParser`, thêm `VectorDBConnector`, `AccessPolicy`, `PIIRedactor`, `AuditLogger`, `ResponseCache`, nhãn giao thức và khối `alt`. |
| 5 | Chatbot AI | Soạn nháp ADR-0001 và ADR-0002 | Viết 2 ADR theo mẫu Michael Nygard cho D1 và D3. | Bản nháp đủ 5 mục chuẩn Nygard. | Phần `Consequences` tiêu cực còn sơ sài, chưa nêu rủi ro stale metadata. | SV tự bổ sung chi tiết hệ quả tiêu cực (gánh nặng backup Qdrant, stale metadata, suy giảm HNSW khi filter hẹp). |

### Lab 5: Mô hình C4 & Chiến thuật Model Serving (5 mục)

| # | Công cụ | Mục đích | Prompt (tóm tắt) | Kết quả AI | Đánh giá của SV | Chỉnh sửa |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 6 | Chatbot AI | Ánh xạ chiến thuật kiến trúc (Tactics) | Từ `QA01`, `QA03` đề xuất tactics theo Bass, Clements & Kazman. | Bảng 7 chiến thuật ánh xạ vào `LLM Serving Gateway`. | **Sai thuật ngữ:** AI tự đặt tên *"Semantic Caching"* và *"Auto-Fallback Routing"* không có trong giáo trình. | Sửa lại thành tên chuẩn giáo trình: `Maintain Multiple Copies of Data`, `Degradation` và `Exception Detection`. |
| 7 | Chatbot AI | Sinh bộ sơ đồ C4 Level 1–3 | Sinh mã C4-PlantUML cho System Context, Container và Component `LLM Serving Gateway`. | Bộ 3 sơ đồ C4-PlantUML. | **Lỗi nghiêm trọng:** AI tự thêm *"External OpenAI Fallback"* ở Level 2 (vi phạm PII `TC02`) và lẫn component `PIIRedactor` ra Level 2. | Xóa phần tử "ma" OpenAI, gom `PIIRedactor` vào `IMRS Backend`, thêm `MetricsExporter` và `SHOW_LEGEND()`. |
| 8 | Chatbot AI | Sinh Sequence lỗi & Deployment View | Vẽ kịch bản Circuit Breaker và sơ đồ triển khai mạng nội bộ. | Sơ đồ Mermaid Sequence và Deployment. | Đủ 3 trạng thái Circuit Breaker nhưng Deployment View chưa tách rõ `GPU Server` và `App Server`. | Tách 3 nút `App Server`, `GPU Server (RTX 4090)`, `DB Server` trong vùng `Hospital Intranet`. |
| 9 | Chatbot AI | Dựng bảng tính ước lượng năng lực | Lập bảng công thức tính tải đến, thông lượng, độ sử dụng GPU cho lô 1, 4, 8. | Công thức Excel và bảng kết quả cho 3 mức lô. | Công thức đúng; cần kiểm chứng thủ công để chắc chắn không tính sai độ trễ cộng thêm `MAX_WAIT_TIME`. | Tự tính tay kiểm chứng dòng Lô=1 (`rho=133.33%`) và Lô=4 (`rho=50%`), viết phân tích `Sensitivity Point` `500ms` vs `1ms`. |
| 10 | Chatbot AI | Soạn nháp ADR-0003 & script `batching_sim.py` | Viết ADR chọn cấu hình Dynamic Batching và script mô phỏng `asyncio`. | Nháp ADR-0003 và mã Python `asyncio`. | Tốt, cần gắn số liệu cụ thể từ `capacity_estimation.xlsx`. | Gắn chính xác số liệu `3.3333 req/s`, `6.6667 req/s`, `rho = 50%` và bổ sung hệ quả tiêu cực khi tải thấp. |

### Lab 6: Đánh giá kiến trúc đa tác nhân theo ATAM rút gọn (6 mục)

| # | Công cụ | Mục đích | Prompt (tóm tắt) | Kết quả AI | Đánh giá của SV | Chỉnh sửa |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 11 | Chatbot AI | Nhận diện Architectural Approaches của CAAN | Liệt kê patterns từ mô tả kiến trúc và Sequence Diagram CAAN. | Liệt kê 4 pattern: Orchestrator–Worker, Blackboard, Tool Use, ReAct. | Bỏ sót `RAG` (`SummaryAgent`) và đặc điểm `Direct Actuation` thiếu cổng duyệt. | Bổ sung `RAG` và `Direct Actuation` vào bảng Approaches. |
| 12 | Chatbot AI | Đề xuất Utility Tree | Tạo Utility Tree 7 thuộc tính chất lượng kèm `(Importance, Difficulty)`. | 8 kịch bản gắn nhãn H/M/L. | AI đánh giá `S1` (Prompt Injection), `S4` (Ghi lịch nhầm), `S5` (Lặp vô hạn) ở mức trung bình vì chưa hiểu bối cảnh bệnh viện. | Hiệu chỉnh `S1`, `S4`, `S5` lên `(H, H)` và `S3`, `S7` lên `H` importance; ghi rõ lý do từng thay đổi. |
| 13 | Chatbot AI | Red-team phân tích 4 kịch bản `(H, H)` | Đóng vai đánh giá viên ATAM phân tích Risks, Non-risks, Sensitivity, Trade-off. | Phân tích chi tiết 4 kịch bản và 3 câu hỏi khó mỗi kịch bản. | **False Positive:** AI cảnh báo lặp vô hạn gây *"tăng hóa đơn API OpenAI"* dù hệ thống chạy GPU nội bộ (`TC01`). | Sửa tác động của `S5` thành nghẽn `1 GPU RTX 4090` ảnh hưởng 100 bác sĩ; bổ sung rủi ro lộ khóa Redis `task:<id>`. |
| 14 | Chatbot AI | Thiết kế Docker Sandbox & Guardrails | Đề xuất cấu hình `Dockerfile` / `docker run` và `Execution Governor`. | Cấu hình Docker với `--network none`, `--memory=256m`, `--cap-drop=ALL`. | Rất hữu ích ở các cờ bảo mật Linux; tuy nhiên cần bổ sung giải thích chi tiết bằng tiếng Việt và lập luận vì sao không dùng prompt-only. | Viết bảng ánh xạ từng cờ Docker với mối đe dọa và tự viết bài giải trình `>= 300` từ. |
| 15 | Chatbot AI | Soạn nháp ADR-0004 & `execution_governor.py` | Viết ADR guardrails và máy trạng thái `Execution Governor`. | Nháp ADR-0004 và mã Python. | Mã Python ban đầu chưa có `TOKEN_BUDGET`. | Bổ sung kiểm tra `TOKEN_BUDGET` và 3 kịch bản chạy kiểm chứng trên laptop. |
| 16 | Chatbot AI | Hỗ trợ tổng hợp bảng so sánh Người – AI | Phân loại phát hiện vào 4 nhóm (Chỉ nhóm / Chỉ AI / Cả hai / False Positive). | Bảng phân loại sơ bộ. | AI có xu hướng làm nhẹ các *false positive* của chính mình. | SV tự bổ sung đầy đủ 2 ví dụ *false positive* cụ thể (hóa đơn OpenAI, Redis Geo-replication) và viết phần phản tư. |

### Lab 7: Hồ sơ SAD theo arc42, LLMOps & Docs-as-Code (5 mục)

| # | Công cụ | Mục đích | Prompt (tóm tắt) | Kết quả AI | Đánh giá của SV | Chỉnh sửa |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 17 | Chatbot AI | Dựng khung arc42 và ma trận truy vết | Ánh xạ sản phẩm Lab 1–6 vào 12 mục arc42 và tạo bảng truy vết ASR. | Khung 12 mục arc42 và bảng truy vết. | Đầy đủ cấu trúc; cần rà soát tên thành phần thống nhất tuyệt đối giữa mục 5 và mục 6. | Chuẩn hóa tên `RecordParser`, `VectorDBConnector`, `QueryOrchestrator`, `PIIRedactor`, `LLM Serving Gateway`. |
| 18 | Chatbot AI | Soạn thảo 12 mục SAD & Executive Summary | Quy trình Nháp – Kiểm – Sửa từ dữ liệu Lab 1–6, không bịa số liệu mới. | Bản nháp SAD và Executive Summary cho Ban Giám đốc. | Bản nháp Executive Summary đầu còn nhiều thuật ngữ (`HNSW`, `cgroups`). | Rút gọn, đổi sang ngôn ngữ quản trị, giữ đúng `15.000 USD / 4 tháng`, gắn dấu vết `<!-- SV sửa: ... -->`. |
| 19 | Chatbot AI | Thiết kế mục LLMOps & sơ đồ vòng đời | Hoàn thiện sơ đồ Mermaid vòng đời LLMOps và trả lời 4 nhóm câu hỏi vận hành. | Sơ đồ vòng đời + mô tả MLflow, Golden Set, Telemetry, K-S Drift. | Sơ đồ đầu thiếu người phê duyệt trước Canary và nhánh `AuditLogger` / `Rollback`. | Bổ sung cổng người phê duyệt, `AuditLogger` và nhánh `Rollback` tức thì về bản ổn định. |
| 20 | Chatbot AI | Sinh script K-S Drift & giải thích GitHub Actions | Viết `ks_drift_demo.py` và giải thích từng bước `.github/workflows/docs-check.yml`. | Script Python kiểm định K-S và giải thích workflow CI. | Chính xác; bổ sung cài đặt dự phòng bằng thư viện chuẩn để chạy không cần `scipy`. | Chạy kiểm chứng script trên máy cá nhân và kiểm tra trước các quy tắc lint/ADR/secret scan. |
| 21 | Chatbot AI | AI Review rà soát chéo toàn bộ `docs/SAD.md` | Kiểm tra nhất quán thuật ngữ Glossary, truy vết ASR, phát hiện `[CẦN BỔ SUNG]`. | Báo cáo rà soát không còn `[CẦN BỔ SUNG]` và chỉ ra 2 chỗ lệch tên viết tắt. | AI review bắt tốt lỗi chính tả/thuật ngữ nhưng không phát hiện được thiếu hướng dẫn thực hành PR trên GitHub. | Bổ sung hướng dẫn thao tác GitHub Actions & Peer Review trong `README.md`. |

---

## Phần 2: Bài Phản tư Tổng hợp (Lab 4–7)

Qua chuỗi 4 bài thực hành **Lab 4–7** áp dụng AI tạo sinh vào quy trình kiến trúc phần mềm cho hệ thống **IMRS**, bài học lớn nhất mà nhóm rút ra là: **AI là một trợ lý tăng tốc xuất sắc về cấu trúc và chi tiết kỹ thuật, nhưng không thể thay thế tư duy ngữ cảnh và trách nhiệm quyết định của người kiến trúc sư.**

**AI đã giúp gì?**
1. **Tăng tốc chuyển hóa từ yêu cầu sang bản nháp thiết kế:** Trong Lab 4 và Lab 7, AI giúp dựng nhanh bảng *Architectural Drivers*, cấu trúc *ADR theo mẫu Michael Nygard* và bộ khung *12 mục arc42*, giúp nhóm dành nhiều thời gian hơn cho việc phân tích đánh đổi thay vì định dạng văn bản.
2. **Mở rộng góc nhìn phản biện (Red-teaming) và kỹ thuật hạ tầng:** Ở Lab 6, khi đóng vai chuyên gia ATAM, AI liệt kê rất nhanh các vector tấn công đặc thù của hệ agentic (*Indirect Prompt Injection*, *Code Execution RCE*) và cung cấp chính xác các cờ bảo mật Linux (`--network none`, `--cap-drop=ALL`, `--pids-limit`) mà nếu tự tra cứu từ đầu sẽ tốn rất nhiều thời gian.
3. **Sinh mã sơ đồ (Diagram-as-Code) và script kiểm chứng:** AI sinh nhanh mã Mermaid, C4-PlantUML và các script Python chuẩn (`rag_poc.py`, `batching_sim.py`, `execution_governor.py`, `ks_drift_demo.py`) để kiểm chứng khái niệm trực tiếp trên laptop.

**AI đã sai hoặc thiếu ở đâu?**
1. **Ảo giác thuật ngữ và thêm phần tử "ma":** Ở Lab 5, AI tự bịa tên chiến thuật không có trong giáo trình Bass et al. (*"Semantic Caching"*) và tự thêm dịch vụ đám mây (*"External OpenAI Fallback"*) vào sơ đồ C4 bất chấp ràng buộc PII (`TC02`) đã nêu rõ trong prompt.
2. **Đánh giá sai bối cảnh hạ tầng & stakeholder (*False Positives*):** Ở Lab 6, AI mặc định bối cảnh hệ thống web cloud nên cảnh báo *"vòng lặp vô hạn làm tăng hóa đơn OpenAI"*, bỏ qua thực tế IMRS chạy nội bộ trên **duy nhất 1 GPU RTX 4090** (`TC01`), đồng thời đánh giá thấp mức độ nghiêm trọng của hành động ghi nhầm lịch khám đối với an toàn bệnh nhân.
3. **Thiếu tính nhất quán xuyên suốt các Lab:** Nếu không có bước kiểm tra chéo của sinh viên, AI thường xuyên đổi tên thành phần giữa các sơ đồ (ví dụ `DocumentParser` thay vì `RecordParser` của Lab 2, hoặc bỏ qua `VectorDBConnector`).

**Bài học về vai trò của Kiến trúc sư phần mềm khi làm việc cùng AI:**
Kiến trúc sư không phải là người "copy-paste" đầu ra của AI, mà đóng vai trò **Human-in-the-loop** ở 3 điểm then chốt: (1) **Định hình ngữ cảnh và ràng buộc (`context-pack.md`)** thật chặt chẽ trước khi hỏi; (2) **Kiểm chứng chéo** mọi khẳng định kỹ thuật với tài liệu chính thức (Qdrant, pgvector, giáo trình) và tính toán thủ công các con số năng lực; và (3) **Chịu trách nhiệm cuối cùng** đối với các quyết định đánh đổi (Trade-off Points) gắn với an toàn người bệnh, ngân sách và tiến độ thực tế của tổ chức.
