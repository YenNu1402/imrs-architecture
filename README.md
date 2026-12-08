# IMRS Architecture (`imrs-architecture`)

Kho lưu trữ hồ sơ kiến trúc phần mềm cho hệ thống **Intelligent Medical Record System (IMRS)** — Bài thực hành Lab 4–7 môn **CMU-SE 403: Kiến trúc và Thiết kế Phần mềm (Tích hợp AI/ML)**, Trường Đào tạo Quốc tế – Đại học Duy Tân.

## Cấu trúc thư mục

```text
imrs-architecture/
├── README.md                                  # Tổng quan kho lưu trữ và hướng dẫn
├── AI_LOG.md                                  # Nhật ký sử dụng AI cho Lab 4–7 & bài phản tư
├── context-pack.md                            # Gói ngữ cảnh chuẩn từ Lab 1–3
├── adr/                                       # Architecture Decision Records (Michael Nygard)
│   ├── 0001-chon-vector-store.md              # Lab 4: D1 - Vector Database (Qdrant On-premise)
│   ├── 0002-co-che-phan-quyen-truy-xuat.md    # Lab 4: D3 - Phân quyền RAG (Pre-filter + AccessPolicy)
│   ├── 0003-cau-hinh-dynamic-batching.md      # Lab 5: Cấu hình Dynamic Batching cho LLM Serving
│   └── 0004-guardrails-cho-he-da-tac-nhan.md  # Lab 6: Guardrails hạ tầng cho hệ đa tác nhân CAAN
├── lab4/
│   ├── LAB4_RAG_DESIGN.md                     # Báo cáo thiết kế phân hệ tra cứu tri thức RAG
│   └── rag_poc.py                             # (Mở rộng) PoC Python chuẩn: 5D L2 Embedder + Cosine + Pre-filter
├── lab5/
│   ├── LAB5_C4_SERVING.md                     # Báo cáo C4, Tactics, Sequence lỗi, Deployment, Capacity
│   ├── capacity_estimation.xlsx               # Bảng tính ước lượng năng lực (có công thức Excel)
│   └── batching_sim.py                        # (Mở rộng) Mô phỏng asyncio so sánh batch size 1, 4, 8
├── lab6/
│   ├── LAB6_EVALUATION_REPORT.md              # Báo cáo đánh giá ATAM rút gọn hệ đa tác nhân CAAN
│   └── execution_governor.py                  # (Mở rộng) Máy trạng thái Execution Governor + Token Budget
├── docs/
│   ├── SAD.md                                 # Hồ sơ Kiến trúc Phần mềm (arc42 + LLMOps + Executive Summary)
│   └── ks_drift_demo.py                       # (Mở rộng) Minh họa kiểm định Kolmogorov-Smirnov phát hiện Data Drift
├── .markdownlint.jsonc                        # Cấu hình markdownlint (bỏ qua MD013)
└── .github/
    └── workflows/
        └── docs-check.yml                     # GitHub Actions kiểm tra Markdown, cấu trúc ADR và lộ API key
```

## Hướng dẫn thao tác GitHub cho Lab 7 (Docs-as-Code & Peer Review)

1. **Khởi tạo và đẩy lên GitHub:**
   ```bash
   cd imrs-architecture
   git init
   git branch -M main
   git add .
   git commit -m "docs: complete IMRS architecture deliverables for Lab 4-7"
   git remote add origin <URL_REPO_GITHUB_CUA_BAN>
   git push -u origin main
   ```
2. **Kiểm chứng GitHub Actions (đỏ → xanh):**
   - Tạo nhánh mới: `git checkout -b test/adr-missing-consequences`
   - Tạo tạm tệp `adr/0005-test.md` thiếu mục `## Consequences`, đẩy lên và mở Pull Request vào `main` → Quan sát workflow `Docs Quality Check` báo **đỏ** (chụp ảnh).
   - Bổ sung `## Consequences` (hoặc xóa tệp test), commit & push → Quan sát workflow chuyển **xanh** (chụp ảnh).
3. **Peer Review:**
   - Trao đổi URL repository với nhóm khác để thực hiện tối thiểu 5 bình luận có giá trị trên Pull Request và phản hồi đầy đủ.
# imrs-architecture
