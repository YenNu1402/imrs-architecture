"""
Mô phỏng Dynamic Batching bằng asyncio (Mở rộng Lab 5 - Chỉ dùng thư viện chuẩn Python).
So sánh độ trễ trung bình và thông lượng khi thay đổi BATCH_SIZE (1, 4, 8).
(Thời gian chạy được thu nhỏ theo tỷ lệ 1:20 để chạy nhanh trên laptop).
"""

import asyncio
import statistics
import time
from typing import List, Tuple

SCALE = 0.05  # Thu nhỏ thời gian 20x (0.4s -> 0.02s) để chạy nhanh trên laptop
PROC_TIME = {1: 0.4 * SCALE, 4: 0.6 * SCALE, 8: 0.9 * SCALE}
MAX_WAIT = 0.05 * SCALE  # 50 ms theo tỷ lệ


async def run_simulation(batch_size: int, total_requests: int = 32, arrival_rate: float = 3.3333) -> Tuple[float, float]:
    queue: asyncio.Queue[Tuple[int, float, asyncio.Future[float]]] = asyncio.Queue()
    latencies: List[float] = []
    processed = 0

    async def worker() -> None:
        nonlocal processed
        while processed < total_requests:
            first_item = await queue.get()
            batch = [first_item]
            deadline = time.perf_counter() + MAX_WAIT
            while len(batch) < batch_size and processed + len(batch) < total_requests:
                remaining = deadline - time.perf_counter()
                if remaining <= 0:
                    break
                try:
                    nxt = await asyncio.wait_for(queue.get(), timeout=remaining)
                    batch.append(nxt)
                except asyncio.TimeoutError:
                    break

            # Mô phỏng thời gian GPU xử lý theo kích thước lô thực tế
            base_time = PROC_TIME[1] if len(batch) == 1 else PROC_TIME[batch_size]
            await asyncio.sleep(base_time)
            done_at = time.perf_counter()
            for _, created_at, fut in batch:
                fut.set_result((done_at - created_at) / SCALE)
            processed += len(batch)

    async def producer() -> None:
        interval = (1.0 / arrival_rate) * SCALE
        futs = []
        for idx in range(total_requests):
            loop = asyncio.get_running_loop()
            fut: asyncio.Future[float] = loop.create_future()
            await queue.put((idx, time.perf_counter(), fut))
            futs.append(fut)
            await asyncio.sleep(interval)
        for f in futs:
            latencies.append(await f)

    t0 = time.perf_counter()
    await asyncio.gather(worker(), producer())
    total_sim_time = (time.perf_counter() - t0) / SCALE
    return statistics.mean(latencies), total_requests / total_sim_time


async def main() -> None:
    print("=== Mô phỏng Dynamic Batching (tải đến ~3.33 req/s, 32 yêu cầu) ===")
    for bsize in (1, 4, 8):
        avg_lat, throughput = await run_simulation(bsize)
        print(
            f"Batch Size = {bsize}: Độ trễ trung bình quy đổi = {avg_lat:.3f}s | "
            f"Thông lượng thực tế = {throughput:.2f} req/s"
        )


if __name__ == "__main__":
    asyncio.run(main())
