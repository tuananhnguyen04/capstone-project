"""
tools.py — Định nghĩa các "Kỹ năng" (Skills/Tools) mà AI Agent có thể gọi.

[FIX #3] Đã loại bỏ lệnh gọi HTTP vòng (self-calling) trong generate_quick_quiz.
         AI sẽ trực tiếp sinh câu hỏi thay vì gọi qua HTTP endpoint của chính mình.
"""

import httpx
from langchain_core.tools import tool

# URL nội bộ của Django Backend
DJANGO_BACKEND_URL = "http://localhost:8000"


# ─────────────────────────────────────────────────
# Tool 1: Lấy nội dung bài học từ Django Backend
# ─────────────────────────────────────────────────
@tool
async def get_lesson_content(topic: str) -> str:
    """
    Lấy nội dung bài học và tài liệu từ Sách Giáo Khoa dựa theo chủ đề.
    Dùng tool này khi học sinh hỏi về một bài học, khái niệm, hoặc
    nội dung cụ thể trong chương trình học.

    Args:
        topic: Chủ đề hoặc tên bài học cần tìm kiếm (ví dụ: "đệ quy",
               "định lý Py-ta-go", "phản ứng oxi hóa khử")

    Returns:
        Nội dung bài học dạng text, hoặc thông báo lỗi nếu không tìm thấy.
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{DJANGO_BACKEND_URL}/api/curriculum/search",
                params={"q": topic}
            )
            response.raise_for_status()
            data = response.json()

            lessons = data.get("results", [])
            if not lessons:
                return f"Không tìm thấy bài học nào liên quan đến chủ đề '{topic}' trong hệ thống."

            content_parts = []
            for lesson in lessons[:3]:
                content_parts.append(
                    f"### [{lesson.get('subject', '')}] {lesson.get('title', '')}\n"
                    f"{lesson.get('content', '')}"
                )

            return "\n\n---\n\n".join(content_parts)

    except httpx.RequestError as exc:
        return f"Lỗi kết nối đến Backend: {exc}. Hãy trả lời dựa trên kiến thức chung."
    except httpx.HTTPStatusError as exc:
        return f"Backend trả về lỗi {exc.response.status_code}. Hãy thử lại sau."


# ─────────────────────────────────────────────────
# Tool 2: Kiểm tra tiến độ học tập của học sinh
# ─────────────────────────────────────────────────
@tool
async def check_student_progress(student_id: int, subject: str = "") -> str:
    """
    Lấy thông tin tiến độ học tập và điểm số gần đây của học sinh.
    Dùng tool này khi học sinh hỏi về kết quả bài tập, điểm Quiz,
    hoặc nhờ AI đánh giá thế mạnh/điểm yếu của mình.

    Args:
        student_id: ID của học sinh trong hệ thống.
        subject: Môn học muốn kiểm tra (để trống = lấy tất cả môn).

    Returns:
        Tóm tắt tiến độ học tập và điểm số dưới dạng text.
    """
    try:
        params = {"student_id": student_id}
        if subject:
            params["subject"] = subject

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{DJANGO_BACKEND_URL}/api/users/progress",
                params=params
            )
            response.raise_for_status()
            data = response.json()

            progress = data.get("progress", {})
            avg_score = progress.get("average_score", 0)
            total_quizzes = progress.get("total_quizzes", 0)
            weak_topics = progress.get("weak_topics", [])

            summary = (
                f"Tien do hoc tap:\n"
                f"- Da hoan thanh: {total_quizzes} bai Quiz\n"
                f"- Diem trung binh: {avg_score:.1f}/10\n"
            )
            if weak_topics:
                summary += f"- Cac phan can on them: {', '.join(weak_topics)}\n"

            return summary

    except (httpx.RequestError, httpx.HTTPStatusError):
        # [FIX #3] Fallback nhẹ nhàng thay vì expose lỗi hệ thống
        return "Chưa thể lấy dữ liệu tiến độ lúc này. AI sẽ hỗ trợ dựa trên ngữ cảnh hội thoại."


# ─────────────────────────────────────────────────
# Tool 3: Sinh câu hỏi quiz nhanh (NO self-HTTP call)
# ─────────────────────────────────────────────────
@tool
def generate_quick_quiz(topic: str, num_questions: int = 3) -> str:
    """
    Sinh ra các câu hỏi trắc nghiệm nhanh về một chủ đề vừa được học.
    Dùng tool này khi AI muốn đề xuất kiểm tra nhanh sau khi giải thích
    một khái niệm cho học sinh.

    [FIX #3] Function này KHÔNG còn gọi HTTP endpoint của chính nó nữa.
    AI sẽ tự tạo câu hỏi dựa trên kiến thức của model.

    Args:
        topic: Chủ đề cần tạo câu hỏi (ví dụ: "hàm đệ quy")
        num_questions: Số lượng câu hỏi (mặc định 3, tối đa 5)

    Returns:
        Hướng dẫn để AI tự sinh câu hỏi trắc nghiệm về chủ đề.
    """
    num_questions = min(num_questions, 5)
    return (
        f"Hãy tạo {num_questions} câu hỏi trắc nghiệm (A/B/C/D) về chủ đề '{topic}', "
        f"phù hợp với chương trình THPT Việt Nam. "
        f"Đánh dấu đáp án đúng bằng dấu *. Trình bày rõ ràng, ngắn gọn."
    )


# Danh sách tất cả tools để import vào agent.py
ALL_TOOLS = [get_lesson_content, check_student_progress, generate_quick_quiz]
