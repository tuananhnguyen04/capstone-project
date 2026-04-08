"""
tools.py — Định nghĩa các "Kỹ năng" (Skills/Tools) mà AI Agent có thể gọi.

[FIX #3] Đã loại bỏ lệnh gọi HTTP vòng (self-calling) trong generate_quick_quiz.
         AI sẽ trực tiếp sinh câu hỏi thay vì gọi qua HTTP endpoint của chính mình.
"""

import os
import httpx
from langchain_core.tools import tool
from google.cloud import discoveryengine
from google.oauth2 import service_account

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

    credentials_path = "/app/credentials.json"
    
    # [FIX] Explicitly load service account to solve 401 Auth errors
    creds = None
    if os.path.exists(credentials_path):
        creds = service_account.Credentials.from_service_account_file(credentials_path)

    client = discoveryengine.SearchServiceClient(credentials=creds)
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
def generate_quick_quiz(topic: str, context: str = "", num_questions: int = 3) -> str:
    """
    Sinh bài tập Trắc nghiệm (Multiple Choice) chuyên sâu từ trang sách hoặc chủ đề.
    Dùng công cụ này khi user yêu cầu "cho bài tập về trang này", 
    "kiểm tra tôi", hoặc "flashcard".

    Args:
        topic: Chủ đề (VD: 'đạo hàm') hoặc 'trang sách hiện tại'.
        context: Chữ được bôi đen hoặc nội dung văn bản từ sách gửi lên (nếu có).
        num_questions: Số lượng câu (mặc định 3, tối đa 5).

    Returns:
        Một chỉ thị bắt buộc LLM phải nhả ra (output) định dạng JSON.
    """
    num_questions = min(num_questions, 5)
    
    instruction = (
        f"IMPORTANT INSTRUCTION: The user wants an interactive Quiz covering '{topic}'.\n"
    )
    if context:
         instruction += f"Based strictly on this context: '{context[:500]}...'\n"
         
    instruction += (
        f"Generate exactly {num_questions} Multiple Choice questions.\n"
        "You MUST output the result as a raw JSON block wrapped in ```json\n\n```. "
        "Each question MUST follow this schema:\n"
        "[\n"
        "  {\n"
        "    \"question\": \"Nội dung câu hỏi?\",\n"
        "    \"options\": [\"Đáp án A\", \"Đáp án B\", \"Đáp án C\", \"Đáp án D\"],\n"
        "    \"correct_index\": 0,\n"
        "    \"explanation\": \"Giải thích ngắn gọn tại sao đúng.\"\n"
        "  }\n"
        "]\n"
        "Do NOT output any other conversational text before or after the JSON block. Only the JSON block."
    )
    
    return instruction


# Danh sách tất cả tools để import vào agent.py
ALL_TOOLS = [search_agent_builder, check_student_progress]
