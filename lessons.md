# 📓 EduTutor Lessons Learned

Đây là nơi lưu trữ các bài học kinh nghiệm để AI tự cải thiện và giảm lỗi theo thời gian.

## 🎓 Kiến thức Bloom & Mastery
- *2026-05-07:* 
    - Cấu trúc Bloom chuẩn gồm 6 mức: 1. Nhận biết, 2. Thông hiểu, 3. Vận dụng, 4. Phân tích, 5. Đánh giá, 6. Sáng tạo.
    - Ngưỡng Mastery học tập tinh thông là **80%**. Dưới ngưỡng này phải học lại/remediation.
    - **Logic Skip:** Nếu Chapter Test >= 80%, tự động đánh dấu toàn bộ bài học trong chương là `COMPLETED` và mở khóa chương tiếp theo.

## 🛠️ Kỹ thuật & Hệ thống
- *2026-05-07:*
    - Khi sync PDF, cần chia nhỏ thành `ContentChunk` để AI xử lý RAG chính xác hơn, tránh bị tràn context window.
    - **Cảnh báo Tool:** Cẩn thận khi dùng `multi_replace_file_content` với các khối mã lớn hoặc range lân cận nhau. Tool có thể gây hỏng code nếu so khớp không chính xác. Ưu tiên dùng `replace_file_content` cho các hàm quan trọng.
    - **Bloom Analysis:** Luôn khởi tạo `bloom_stats` với đủ 6 mức (1-6) để tránh lỗi khi tính toán tỷ lệ phần trăm cho các mức không có câu hỏi nào.

## ⚠️ Quy trình & Kỷ luật (Protocol Adherence)
- *2026-05-07:*
    - **Lỗi Windows Shell:** TUYỆT ĐỐI không dùng `&&` trên Windows/Powershell. Phải chạy lệnh riêng biệt.
    - **Lỗi Import Runtime:** Cẩn thận với việc import cục bộ bên trong hàm. Nếu hàm khác sử dụng lại (như `timezone.now()`), phải đưa lên đầu file để tránh `NameError`.
    - **Planning Rule:** Việc bỏ qua bước lập Plan dẫn đến lỗi hỏng code hàng loạt. Phải tuân thủ **Rule 1: Planning Supremacy** trong mọi tình huống.
    - **Self-Healing:** Khi gặp lỗi nộp bài, hãy kiểm tra tính đồng bộ giữa AI Service Response và Backend Internal View.
