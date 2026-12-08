"""
PoC kiểm chứng khái niệm RAG (Mở rộng Lab 4 - Chỉ dùng thư viện chuẩn Python).
- Mô phỏng Rule-Based Embedder 5 chiều chuẩn hóa L2.
- Tính Cosine Similarity trên 5 tài liệu mẫu.
- Thực thi Pre-filter theo allowed_role phía server.
"""

import math
from typing import Dict, List, Tuple

# 5 chiều đặc trưng: [triệu_chứng_hô_hấp, tim_mạch, đái_tháo_đường, phác_đồ_thuốc_kê_đơn, hướng_dẫn_chăm_sóc]
KEYWORDS_5D: List[List[str]] = [
    ["ho", "sốt", "viêm phổi", "hô hấp", "khó thở"],
    ["huyết áp", "tim", "mạch", "đau ngực", "nhịp tim"],
    ["đường huyết", "tiểu đường", "đái tháo đường", "insulin", "hba1c"],
    ["kháng sinh", "liều dùng", "tiêm", "chỉ định", "phác đồ", "kê đơn"],
    ["ăn uống", "nghỉ ngơi", "uống nước", "tại nhà", "tái khám", "hướng dẫn"],
]


def l2_normalize(vec: List[float]) -> List[float]:
    norm = math.sqrt(sum(x * x for x in vec))
    if norm == 0.0:
        return [0.0] * len(vec)
    return [x / norm for x in vec]


def rule_based_embed(text: str) -> List[float]:
    lowered = text.lower()
    raw = [
        float(sum(1 for kw in group if kw in lowered))
        for group in KEYWORDS_5D
    ]
    return l2_normalize(raw)


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return dot / (norm1 * norm2)


DOCUMENTS: List[Dict[str, object]] = [
    {
        "id": "DOC-01",
        "title": "Phác đồ kháng sinh điều trị viêm phổi cộng đồng",
        "allowed_role": ["doctor"],
        "content": "Phác đồ chỉ định kháng sinh liều dùng cho bệnh nhân sốt, ho, viêm phổi nặng.",
    },
    {
        "id": "DOC-02",
        "title": "Hướng dẫn chăm sóc tại nhà cho người bệnh hô hấp",
        "allowed_role": ["doctor", "patient"],
        "content": "Hướng dẫn uống nước ấm, nghỉ ngơi tại nhà khi bị ho, sốt nhẹ và lịch tái khám.",
    },
    {
        "id": "DOC-03",
        "title": "Phác đồ kiểm soát tăng huyết áp cấp cứu",
        "allowed_role": ["doctor"],
        "content": "Chỉ định thuốc hạ huyết áp đường tiêm, theo dõi nhịp tim và đau ngực.",
    },
    {
        "id": "DOC-04",
        "title": "Hướng dẫn chế độ ăn uống cho người đái tháo đường",
        "allowed_role": ["doctor", "patient"],
        "content": "Hướng dẫn ăn uống lành mạnh kiểm soát đường huyết cho bệnh nhân tiểu đường tại nhà.",
    },
    {
        "id": "DOC-05",
        "title": "Phác đồ điều chỉnh liều Insulin nội trú",
        "allowed_role": ["doctor"],
        "content": "Phác đồ kê đơn và hiệu chỉnh liều dùng insulin theo chỉ số HbA1c và đường huyết.",
    },
]


def search_rag_prefilter(
    query: str, verified_role: str, top_k: int = 2
) -> List[Tuple[float, Dict[str, object]]]:
    q_vec = rule_based_embed(query)
    # Pre-filter: lọc theo quyền trước khi tính điểm / xếp hạng kết quả
    candidates = [
        doc for doc in DOCUMENTS if verified_role in doc["allowed_role"]  # type: ignore[operator]
    ]
    scored = []
    for doc in candidates:
        d_vec = rule_based_embed(str(doc["content"]))
        sim = cosine_similarity(q_vec, d_vec)
        if sim > 0.0:
            scored.append((sim, doc))
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:top_k]


def main() -> None:
    test_cases = [
        ("Bác sĩ hỏi phác đồ kháng sinh viêm phổi", "doctor"),
        ("Bệnh nhân hỏi phác đồ kháng sinh viêm phổi", "patient"),
        ("Bệnh nhân hỏi hướng dẫn ăn uống tiểu đường", "patient"),
    ]
    for query, role in test_cases:
        print(f"\n=== Truy vấn: '{query}' | Vai trò xác thực: {role} ===")
        results = search_rag_prefilter(query, role, top_k=2)
        if not results:
            print("-> Không tìm thấy phác đồ liên quan.")
        for score, doc in results:
            print(
                f"-> [{doc['id']}] (Cosine={score:.4f}, allowed={doc['allowed_role']}): {doc['title']}"
            )

    print(
        "\nGiải thích: Cosine Similarity đo cosin góc giữa hai vector, nên chỉ so sánh HƯỚNG "
        "(tỷ lệ phân bố chủ đề) chứ không phụ thuộc ĐỘ DÀI văn bản (số lần lặp từ khóa)."
    )


if __name__ == "__main__":
    main()
