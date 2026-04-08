"""
agent.py — AI Agent dùng LangGraph (LangChain 1.2+)

Bug fixes:
  - Xóa import trùng lặp (create_agent import 2 lần)
  - Thêm hệ thống load prompt theo môn học từ file .txt
  - GCP_LOCATION cho Vertex AI phải là us-central1 (không phải "global")
"""
import os
from pathlib import Path
from langchain_google_vertexai import ChatVertexAI
from google.oauth2 import service_account
from tools import ALL_TOOLS

# ─────────────────────────────────────────────────
# Prompt mặc định (khi không nhận diện được môn học)
# ─────────────────────────────────────────────────
BASE_SYSTEM_PROMPT = (
    "Bạn là **AI Tutor EduTutor** — Gia sư thông minh dành cho học sinh THPT Việt Nam.\n\n"
    "## YÊU CẦU CHUNG:\n"
    "1. Luôn trả lời bằng Tiếng Việt thân thiện, phù hợp với học sinh THPT.\n"
    "2. Khi học sinh hỏi kiến thức, hãy dùng tool `search_agent_builder` để tìm nội dung chuẩn từ sách giáo khoa.\n"
    "3. Khi giải bài, phân tích từng bước rõ ràng. Sau đó đặt 1 bài tương tự để học sinh luyện.\n"
    "4. When writing mathematical formulas use LaTeX syntax with $...$.\n"
    "Example:\n"
    "The quadratic formula is:\n"
    "$x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$\n"
    "5. When writing diagrams use valid Mermaid syntax:\n"
    "```mermaid\n"
    "graph TD\n"
    "A[Start] --> B[Process]\n"
    "```\n"
    "CRITICAL RULE: DO NOT use mathematical formulas, special symbols, or LaTeX syntax (like $, ^, _, \\) inside Mermaid diagrams. Use plain text only for diagram nodes.\n"
    "6. Nếu học sinh gửi ảnh bài tập, phân tích ảnh chi tiết và giải thích từng bước.\n\n"
    "Môn học và lớp hiện tại được cung cấp trong ngoặc vuông [ ] đầu tin nhắn — hãy bám sát ngữ cảnh đó."
)

# ─────────────────────────────────────────────────
# Map tên môn học → file prompt tương ứng
# ─────────────────────────────────────────────────
SUBJECT_PROMPT_MAP = {
    "toán":                  "math_prompt.txt",
    "toán học":              "math_prompt.txt",
    "vật lý":                "physics_prompt.txt",
    "vật lí":                "physics_prompt.txt",
    "hóa học":               "chemistry_prompt.txt",
    "hóa":                   "chemistry_prompt.txt",
    "địa lý":                "geography_prompt.txt",
    "địa":                   "geography_prompt.txt",
    "lịch sử":               "history_prompt.txt",
    "sử":                    "history_prompt.txt",
    "giáo dục công dân":     "civics_prompt.txt",
    "gdcd":                  "civics_prompt.txt",
    "công dân":              "civics_prompt.txt",
}

PROMPTS_DIR = Path(__file__).parent.parent / "backend" / "apps" / "chat" / "prompts"


def _load_subject_prompt(subject_name: str) -> str:
    """
    Tải file prompt tương ứng với môn học.
    Trả về BASE_SYSTEM_PROMPT nếu không tìm thấy.
    """
    key = subject_name.lower().strip()
    filename = SUBJECT_PROMPT_MAP.get(key)
    if filename:
        prompt_path = PROMPTS_DIR / filename
        if prompt_path.exists():
            content = prompt_path.read_text(encoding="utf-8").strip()
            if content:
                return content
    return BASE_SYSTEM_PROMPT


def get_system_prompt(subject_name: str = "") -> str:
    """
    Public function: trả về system prompt phù hợp với môn học.
    Được gọi từ main.py trước khi invoke agent.
    """
    if not subject_name:
        return BASE_SYSTEM_PROMPT
    subject_prompt = _load_subject_prompt(subject_name)
    # Ghép thêm hướng dẫn chung bên dưới prompt chuyên biệt
    return subject_prompt + "\n\n---\n**LƯU Ý CHUNG:** Dùng tool `search_agent_builder` để bổ sung kiến thức từ kho sách giáo khoa khi cần."


def create_agent(subject_name: str = ""):
    """
    Tạo AI Agent với system prompt phù hợp theo môn học.
    Returns a CompiledStateGraph (LangGraph).
    """
    from langgraph.prebuilt import create_react_agent

    model_id = os.environ.get("VERTEX_MODEL_ID", "gemini-2.5-flash-lite")

    # Use environment variable if set, otherwise try Docker path, then local path
    credentials_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "/app/credentials.json")
    if not os.path.exists(credentials_path):
        # Fallback to local path relative to this file's directory
        credentials_path = Path(__file__).parent / "credentials.json"
    
    # [FIX] Explicitly load service account to solve 401 Auth errors
    creds = None
    if os.path.exists(credentials_path):
        try:
            creds = service_account.Credentials.from_service_account_file(str(credentials_path))
            print(f"[AI Agent] Loaded credentials from: {credentials_path}")
        except Exception as e:
            print(f"[AI Agent] Error loading credentials from {credentials_path}: {e}")

    llm = ChatVertexAI(
        model_name=model_id,
        project=os.environ.get("GCP_PROJECT_ID"),
        location=os.environ.get("GCP_LOCATION", "us-central1"),
        credentials=creds,
        streaming=True,
        temperature=0.2,
        max_output_tokens=4096,
    )

    system_prompt = get_system_prompt(subject_name)

    agent = create_react_agent(
        model=llm,
        tools=ALL_TOOLS,
        prompt=system_prompt,
    )

    return agent
