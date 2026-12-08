"""
Minh họa kiểm định Kolmogorov-Smirnov (K-S) phát hiện Data Drift (Mở rộng Lab 7).
So sánh phân phối độ dài câu hỏi (số từ) giữa giai đoạn tham chiếu và giai đoạn hiện tại.
"""

import math
import random
from typing import List, Tuple


def ks_2samp_stdlib(sample1: List[int], sample2: List[int]) -> Tuple[float, float]:
    """Tính thống kê D của kiểm định K-S hai mẫu và p-value xấp xỉ (không cần scipy)."""
    n1, n2 = len(sample1), len(sample2)
    all_vals = sorted(set(sample1 + sample2))
    s1 = sorted(sample1)
    s2 = sorted(sample2)

    def ecdf(sorted_arr: List[int], x: int) -> float:
        # Đếm số phần tử <= x
        lo, hi = 0, len(sorted_arr)
        while lo < hi:
            mid = (lo + hi) // 2
            if sorted_arr[mid] <= x:
                lo = mid + 1
            else:
                hi = mid
        return lo / len(sorted_arr)

    d_stat = max(abs(ecdf(s1, v) - ecdf(s2, v)) for v in all_vals)
    en = math.sqrt((n1 * n2) / (n1 + n2))
    # Xấp xỉ Smirnov
    lam = (en + 0.12 + 0.11 / en) * d_stat
    p_val = min(1.0, max(0.0, 2.0 * sum(((-1) ** (k - 1)) * math.exp(-2 * (k ** 2) * (lam ** 2)) for k in range(1, 10))))
    return d_stat, p_val


def main() -> None:
    random.seed(42)
    # Giai đoạn tham chiếu: câu hỏi ngắn gọn trung bình ~12 từ
    ref_lengths = [max(4, int(random.gauss(12, 3))) for _ in range(200)]
    # Giai đoạn hiện tại (bị drift): bác sĩ dán cả đoạn bệnh án dài ~28 từ
    cur_lengths = [max(6, int(random.gauss(28, 6))) for _ in range(200)]

    d_stat, p_val = ks_2samp_stdlib(ref_lengths, cur_lengths)
    print(f"Tham chiếu (n={len(ref_lengths)}): TB = {sum(ref_lengths)/len(ref_lengths):.2f} từ")
    print(f"Hiện tại   (n={len(cur_lengths)}): TB = {sum(cur_lengths)/len(cur_lengths):.2f} từ")
    print(f"Kết quả kiểm định K-S: D = {d_stat:.4f}, p-value = {p_val:.6f}")
    if p_val < 0.05:
        print("CẢNH BÁO DATA DRIFT (p < 0.05): Cần rà soát prompt, chunking và golden set!")
    else:
        print("Không phát hiện Data Drift đáng kể.")


if __name__ == "__main__":
    main()
