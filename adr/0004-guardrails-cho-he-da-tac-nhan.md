# ADR-0004: Thiết kế Guardrails ở tầng hạ tầng và điều phối cho hệ đa tác nhân CAAN

## Status

Accepted (2026-12-09)

## Context

Đánh giá ATAM rút gọn trên kiến trúc ban đầu của phân hệ **Clinical Assistant Agent Network (CAAN)** đã phát hiện 3 nhóm rủi ro nghiêm trọng:
1. Vòng lặp ReAct không giới hạn làm cạn tài nguyên trên **1 GPU RTX 4090** (`TC01`, `QA01`).
2. `DataAnalysisAgent` thực thi mã Python tự sinh trực tiếp trên máy chủ ứng dụng bằng tài khoản dịch vụ backend, tạo lỗ hổng RCE và lộ dữ liệu PII (`TC02`, `QA02`).
3. `SchedulingAgent` tự động ghi lịch khám không có bước xác nhận của bác sĩ, kết hợp rủi ro *Indirect Prompt Injection* từ kho RAG và dùng chung khóa Redis `task:<id>` thiếu cô lập.

## Decision

Áp dụng kiến trúc phòng thủ theo chiều sâu (**Defense-in-Depth**) bằng cách triển khai các cơ chế **Guardrails cưỡng bức ở tầng mã điều phối và hạ tầng**, thay vì chỉ dựa vào hướng dẫn trong prompt của LLM:
1. Bọc `OrchestratorAgent` bằng **`Execution Governor`** (`MAX_GOVERNOR_LOOPS = 5`, `TOKEN_BUDGET = 8192`, `TOTAL_TIMEOUT = 20s`, retry backoff có giới hạn).
2. Thực thi `CodeExecutionTool` trong **Docker Sandbox** tách biệt (`--user sandbox`, `--network none`, `--memory=256m --cpus=0.5`, `--read-only`, `--pids-limit=64`, `timeout 5s`).
3. Áp dụng cổng **Human-in-the-loop** bắt buộc cho mọi hành động ghi (`SchedulingAgent` chỉ tạo bản nháp chờ bác sĩ xác nhận).
4. Cô lập khóa Redis theo `patient:<pid>:session:<sid>:task:<tid>`, áp dụng **Least Privilege** cho từng tool, đánh dấu văn bản RAG là dữ liệu không tin cậy và ghi **Audit Log** 100% lời gọi tool vào `AILog`.

## Alternatives Considered

1. **Chỉ bổ sung quy tắc an toàn vào System Prompt của LLM (Prompt-only Guardrails):**
   - *Lý do loại bỏ:* LLM hoạt động theo xác suất và dễ bị vượt qua bởi *Indirect Prompt Injection* hoặc suy giảm chú ý trong ngữ cảnh dài; không thể chặn được mã Python độc hại khi đã sinh ra hay ngắt vòng lặp ở mức hạ tầng.
2. **Loại bỏ hoàn toàn `DataAnalysisAgent` và `SchedulingAgent`:**
   - *Lý do loại bỏ:* Làm mất tính năng phân tích chỉ số xét nghiệm và hỗ trợ đặt lịch tái khám theo mục tiêu nghiệp vụ của CAAN; trong khi áp dụng Sandbox và Human-in-the-loop vẫn giữ được tính năng mà vẫn đảm bảo an toàn.

## Consequences

- **Hệ quả tích cực:**
  - Chặn đứng nguy cơ RCE trên máy chủ ứng dụng, bảo vệ tuyệt đối dữ liệu PII (`QA02`, `TC02`).
  - Bảo vệ GPU RTX 4090 khỏi bị treo bởi vòng lặp vô hạn (`QA01`, `TC01`).
  - Loại bỏ rủi ro ghi nhầm lịch khám nhờ xác nhận của bác sĩ và đảm bảo khả năng kiểm toán 100%.
- **Hệ quả tiêu cực / Rủi ro:**
  - Tăng độ trễ khởi tạo container cho mỗi lần gọi `CodeExecutionTool` (thêm khoảng `100–300 ms`) và đòi hỏi bảo trì image Docker sandbox nội bộ.
  - Bước xác nhận *Human-in-the-loop* làm giảm mức độ tự động hóa hoàn toàn, yêu cầu bác sĩ thao tác thêm một lần xác nhận trên giao diện.
- **Việc cần làm tiếp theo:**
  - Triển khai và kiểm thử đơn vị cho `Execution Governor` (bao gồm kiểm thử vượt `MAX_GOVERNOR_LOOPS` và vượt `TOKEN_BUDGET`).
  - Thực hiện kiểm thử xâm nhập (pentest) nội bộ với kịch bản *Indirect Prompt Injection* và mã Python đọc `/etc/passwd` trong môi trường staging.
