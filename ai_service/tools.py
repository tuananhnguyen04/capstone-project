import os
import httpx
import asyncio
from langchain_core.tools import tool
from pathlib import Path
from utils import get_gcp_credentials

# URL nội bộ của Django Backend
DJANGO_BACKEND_URL = os.environ.get("DJANGO_BACKEND_URL", "http://localhost:8000")

# ─────────────────────────────────────────────────
# Shared Search Client (Singleton)
# ─────────────────────────────────────────────────
_search_client = None

def get_search_client():
    global _search_client
    if _search_client is None:
        from google.cloud import discoveryengine
        creds = get_gcp_credentials()
        _search_client = discoveryengine.SearchServiceClient(credentials=creds)
    return _search_client

# ─────────────────────────────────────────────────
# Tools
# ─────────────────────────────────────────────────

@tool
def search_agent_builder(query: str) -> str:
    """Tìm kiếm kiến thức từ Sách giáo khoa (Vertex AI Search)."""
    project_id = os.environ.get("GCP_PROJECT_ID")
    location = os.environ.get("AGENT_BUILDER_LOCATION", "global")
    data_store_id = os.environ.get("DATA_STORE_ID")
    
    try:
        from google.cloud import discoveryengine
        client = get_search_client()
        serving_config = client.serving_config_path(
            project=project_id, location=location,
            data_store=data_store_id, serving_config="default_config"
        )
        request = discoveryengine.SearchRequest(serving_config=serving_config, query=query, page_size=10)
        response = client.search(request)
        
        results = []
        for res in response.results:
            content = res.document.derived_struct_data.get("extractive_answers", [])
            snippets = [ans.get("content", "") for ans in content]
            if snippets: results.append(snippets[0])
            
        if not results: return f"Không tìm thấy tài liệu cho '{query}'."
        return "\n\n---\n\n".join(results[:3])
    except Exception as e:
        return f"Hiện không thể tra cứu: {e}"

@tool
async def check_student_progress(student_id: int, subject: str = "") -> str:
    """Lấy thông tin tiến độ học tập của học sinh."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{DJANGO_BACKEND_URL}/api/users/progress", params={"student_id": student_id, "subject": subject})
            data = response.json()
            progress = data.get("progress", {})
            return f"Tiến độ: {progress.get('total_quizzes', 0)} bài, điểm TB: {progress.get('average_score', 0):.1f}"
    except: return "Chưa thể lấy dữ liệu tiến độ."

@tool
def generate_quick_quiz(topic: str, num_questions: int = 3) -> str:
    """Tạo nhanh câu hỏi trắc nghiệm ôn tập (Dùng cho Chat)."""
    return f"Hệ thống đang chuẩn bị {num_questions} câu hỏi về {topic}..."

@tool
def python_calculator(code: str) -> str:
    """Sử dụng Python để tính toán chính xác 100%."""
    try:
        from langchain_experimental.utilities import PythonREPL
        repl = PythonREPL()
        result = repl.run(code)
        return f"=== KẾT QUẢ MÁY TÍNH ===\n{result}"
    except Exception as e:
        return f"Error: {str(e)}"

@tool
async def read_textbook_page(page_number: int, subject: str = "Ly", grade_level: int = 12) -> str:
    """Đọc và phân tích một trang cụ thể trong sách giáo khoa."""
    # Tự động tìm đường dẫn media
    base_dir = Path(__file__).parent.parent
    media_path = base_dir / "backend" / "media" / "books" / "pdfs"
    if not media_path.exists():
        media_path = Path("/app/media/books/pdfs")
    
    from pdf_extractor import extract_pages_content
    prefix_map = {"toán": "Toan", "vật lý": "Ly", "hóa học": "Hoa", "địa lý": "Dia", "lịch sử": "Su", "gdcd": "GDCD"}
    prefix = prefix_map.get(subject.lower(), "Ly")
    
    # 1. Lọc đúng sách theo Lớp học
    search_pattern = f"{prefix}_{grade_level}*.pdf"
    matches = list(media_path.glob(search_pattern))
    if not matches:
        return f"Không tìm thấy tài liệu {subject} lớp {grade_level} (Mẫu tìm: {search_pattern})."
    
    pdf_file = str(matches[0])
    
    # 2. Logic Offset
    try:
        import json
        metadata_path = Path(__file__).parent / "books_metadata.json"
        with open(metadata_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)
            offset = metadata.get(f"{prefix}_{grade_level}", {"offset": 0}).get("offset", 0)
    except: offset = 0

    idx = page_number + offset - 1
    try:
        content = await extract_pages_content(pdf_file, idx, idx, fast_mode=True)
        return f"=== NỘI DUNG SÁCH {subject.upper()} LỚP {grade_level} (Trang {page_number}) ===\n{content}"
    except Exception as e: return f"Lỗi đọc trang PDF: {e}"

ALL_TOOLS = [search_agent_builder, check_student_progress, generate_quick_quiz, read_textbook_page, python_calculator]
