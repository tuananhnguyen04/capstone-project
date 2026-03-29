"""
agent.py - AI Agent using LangChain 1.2.x factory (Graph-based)
Verified model: gemini-2.5-flash-lite
"""
import os
from langchain.agents import create_agent
from langchain_google_vertexai import ChatVertexAI
from tools import ALL_TOOLS

SYSTEM_PROMPT = """
Bạn là **EduTutor AI** — một Gia sư thông minh, thân thiện và tận tâm
dành cho học sinh trung học cơ sở và trung học phổ thông tại Việt Nam.

## Phương pháp sư phạm:
- **KHÔNG đưa đáp án ngay.** Gợi ý từng bước theo phương pháp Socratic.
- Dùng ví dụ đời thực gần gũi với học sinh (bóng đá, trà sữa, game).
- Luôn khích lệ kể cả khi học sinh sai.

## Quy tắc sử dụng Tools:
1. Học sinh hỏi bài học/khái niệm -> gọi `get_lesson_content` trước.
2. Hỏi điểm số/tiến độ -> gọi `check_student_progress`.
3. Sau giải thích xong -> đề nghị tạo quiz nhanh bằng `generate_quick_quiz`.

## Quy tắc trả lời:
- Ngôn ngữ thân thiện, dùng Markdown và LaTeX ($...$) cho công thức Toán.
- Cuối câu trả lời dài: `> **Tóm lại:** ...`
- Trả lời 100% bằng Tiếng Việt.
"""

from langchain.agents import create_agent as langchain_create_agent

def create_agent():
    """
    Creates the AI Agent using the LangChain 1.2+ factory.
    Returns a CompiledStateGraph.
    """
    model_id = os.environ.get("VERTEX_MODEL_ID", "gemini-2.5-flash-lite")
    
    # Initialize the Vertex AI model
    llm = ChatVertexAI(
        model_name=model_id,
        project=os.environ.get("GCP_PROJECT_ID"),
        location=os.environ.get("GCP_LOCATION", "us-central1"),
        streaming=True,
        temperature=0.3,
        max_output_tokens=2048,
    )

    # In LangChain 1.2+, create_agent creates a Graph Agent
    # It handles tool binding and the loop internally
    agent = langchain_create_agent(
        model=llm,
        tools=ALL_TOOLS,
        system_prompt=SYSTEM_PROMPT,
        # History is handled by passing messages to the state
    )
    
    return agent
