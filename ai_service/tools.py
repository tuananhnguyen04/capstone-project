"""
tools.py — Định nghĩa các "Kỹ năng" (Skills/Tools) mà AI Agent có thể gọi.

[FIX #3] Đã loại bỏ lệnh gọi HTTP vòng (self-calling) trong generate_quick_quiz.
         AI sẽ trực tiếp sinh câu hỏi thay vì gọi qua HTTP endpoint của chính mình.
"""

import os
import httpx
from langchain_core.tools import tool
from google.cloud import discoveryengine

# URL nội bộ của Django Backend — đối với dev local dùng localhost
DJANGO_BACKEND_URL = os.environ.get("DJANGO_BACKEND_URL", "http://localhost:8000")


# ─────────────────────────────────────────────────
# Tool 1: Lấy nội dung từ Vertex AI Search / Agent Builder
# ─────────────────────────────────────────────────
@tool
def search_agent_builder(query: str) -> str:
    """
    Tìm kiếm câu trả lời / tư liệu cho bài học từ Sách giáo khoa 
    trong kho lưu trữ Agent Builder (Vertex AI Search).
    Dùng công cụ này khi học sinh hỏi điều gì đó về kiến thức môn học
    hoặc cần lấy nội dung bài học.

    Args:
        query: Chủ đề hoặc câu hỏi tìm kiếm (ví dụ: "cách giải đạo hàm hàm số mũ").
        
    Returns:
        Nội dung trích xuất từ sách giáo khoa trong kho tri thức Vertex AI.
    """
    project_id = os.environ.get("GCP_PROJECT_ID")
    location = os.environ.get("AGENT_BUILDER_LOCATION", "global")
    data_store_id = os.environ.get("DATA_STORE_ID")
    
    if not all([project_id, location, data_store_id]):
         return "Lỗi cấu hình Agent Builder ID. Vui lòng thử trả lời theo hiểu biết chung."

    client = discoveryengine.SearchServiceClient()
    serving_config = client.serving_config_path(
        project=project_id,
        location=location,
        data_store=data_store_id,
        serving_config="default_config"
    )

    request = discoveryengine.SearchRequest(
        serving_config=serving_config,
        query=query,
        page_size=3
    )
    
    try:
        response = client.search(request)
        results = response.results
        
        if not results:
            return f"Không tìm thấy tài liệu cụ thể nào cho '{query}' trong kho sách này. Hãy trả lời dựa trên kiến thức chuyên môn chuẩn chương trình THPT Việt Nam."
            
        content_parts = []
        for result in results:
            content = result.document.derived_struct_data.get("extractive_answers", [])
            snippets = [ans.get("content", "") for ans in content]
            if snippets:
                content_parts.extend(snippets)
                
        if not content_parts:
            return f"Tài liệu cho '{query}' có tồn tại nhưng kết quả trích xuất rỗng. Hãy trả lời dựa trên kiến thức chuyên môn của bạn."

        return "\n\n---\n\n".join(content_parts)
    except Exception as exc:
        # Log chi tiết lỗi để debug, nhưng không hiển thị ra frontend
        import traceback
        print(f"[search_agent_builder] ERROR: {type(exc).__name__}: {exc}")
        # Fallback mượt mà: AI tự trả lời từ kiến thức gốc
        return f"Kho sách tham chiếu hiện không khả dụng cho '{query}'. Hãy trả lời câu hỏi này dựa trên kiến thức chuyên môn chuẩn chương trình THPT Việt Nam của bạn một cách đầy đủ và chính xác nhất."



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
ALL_TOOLS = [search_agent_builder, check_student_progress, generate_quick_quiz]
