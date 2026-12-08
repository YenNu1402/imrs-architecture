# ADR-0003: Cấu hình Dynamic Batching cho LLM Serving Gateway

## Status

Accepted (2026-12-09)

## Context

`LLM Serving Gateway` chạy trên duy nhất **1 GPU NVIDIA RTX 4090 (24GB VRAM)** (`TC01`) phải phục vụ đồng thời tính năng tra cứu phác đồ (Lab 4) và tóm tắt bệnh án. Ở giờ cao điểm (`QA01`), có **100 bác sĩ** gửi trung bình 1 câu hỏi mỗi 30 giây (tải đến `3.3333 req/s`), với yêu cầu `TTFT <= 3 giây`. Theo kết quả ước lượng năng lực tại [capacity_estimation.xlsx](../lab5/capacity_estimation.xlsx), nếu xử lý tuần tự từng yêu cầu (`BATCH_SIZE = 1`, `0.4s/lô`), thông lượng tối đa chỉ đạt `2.50 req/s` (`rho = 133.33% > 1`), gây nghẽn hàng đợi vô hạn.

## Decision

Cấu hình `BatchScheduler` trong `LLM Serving Gateway` sử dụng **Dynamic Batching** với tham số:
- **`BATCH_SIZE = 4`**
- **`MAX_WAIT_TIME = 50 ms`** (`0.05 s`)

Khi đủ 4 yêu cầu trong hàng đợi hoặc hết `50 ms` kể từ yêu cầu đầu tiên của lô (tùy điều kiện nào đến trước), `BatchScheduler` sẽ đẩy lô sang `Primary LLM Worker`.

## Alternatives Considered

1. **`BATCH_SIZE = 1` (Không gom lô):**
   - *Lý do loại bỏ:* Thông lượng tối đa chỉ đạt `2.50 req/s` so với tải đến `3.3333 req/s` (`rho = 133.33%`), chắc chắn gây tràn hàng đợi và vi phạm `QA01` ở giờ cao điểm.
2. **`BATCH_SIZE = 8, MAX_WAIT_TIME = 50 ms`:**
   - *Lý do loại bỏ:* Dù thông lượng đạt `8.89 req/s` (`rho = 37.50%`), thời gian xử lý mỗi lô tăng lên `0.9s` (tổng độ trễ ước tính `0.95s` chưa kể thời gian RAG `~1-1.5s`), đẩy tổng TTFT sát ngưỡng `3s` và tiêu tốn nhiều KV-cache VRAM hơn trên RTX 4090.
3. **Mua thêm GPU thứ hai để giữ `BATCH_SIZE = 1`:**
   - *Lý do loại bỏ:* Vi phạm ràng buộc phần cứng sẵn có (`TC01`) và gây áp lực lên ngân sách `15.000 USD` (`BC01`).

## Consequences

- **Hệ quả tích cực:**
  - Thông lượng đạt `6.6667 req/s`, hệ số sử dụng GPU ở cao điểm là `50.00%`, đảm bảo hệ thống ổn định và còn 50% dự phòng cho các đợt tăng tải đột ngột.
  - Độ trễ gom lô + xử lý GPU tối đa chỉ `0.65 s`, giúp giữ tổng TTFT (kèm truy xuất RAG) thoải mái dưới ngưỡng `3 giây` (`QA01`).
- **Hệ quả tiêu cực / Rủi ro:**
  - Khi tải thấp (chỉ có 1 bác sĩ gửi câu hỏi), yêu cầu đó có thể phải chờ tối đa `50 ms` (nếu không kích hoạt cơ chế gửi ngay khi hàng đợi rỗng) trước khi GPU bắt đầu xử lý.
  - Độ dài prompt giữa 4 yêu cầu trong cùng một lô có thể chênh lệch nhau, gây lãng phí một phần tính toán đệm (padding) trên GPU.
- **Việc cần làm tiếp theo:**
  - Giám sát chỉ số `batch_fill_rate` và `p95 TTFT` qua `MetricsExporter` để tinh chỉnh `MAX_WAIT_TIME` (trong dải `20–100 ms`) khi triển khai thử nghiệm lâm sàng.
