import os
from pathlib import Path
from typing import Annotated, List, TypedDict, Union
from typing_extensions import TypedDict

from langchain_google_vertexai import ChatVertexAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from tools import ALL_TOOLS
from utils import get_gcp_credentials

# ─────────────────────────────────────────────────
# 1. State & Constants
# ─────────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], lambda x, y: x + y]
    subject_name: str
    grade_level: int
    review_status: str # 'pass' | 'fail'
    review_notes: str

SUBJECT_PROMPT_MAP = {
    "toán": "math_prompt.txt", "toán học": "math_prompt.txt",
    "vật lý": "physics_prompt.txt", "vật lí": "physics_prompt.txt",
    "hóa học": "chemistry_prompt.txt", "hóa": "chemistry_prompt.txt",
}

PROMPTS_DIR = Path(__file__).parent.parent / "backend" / "apps" / "chat" / "prompts"

# ─────────────────────────────────────────────────
# 2. Helper Functions
# ─────────────────────────────────────────────────

def get_system_prompt(subject_name: str, grade_level: int) -> str:
    """Tải và kết hợp prompt hệ thống với prompt chuyên biệt từng môn."""
    base_prompt = (
        "Bạn là **AI Tutor EduTutor** — Gia sư thông minh bậc nhất Việt Nam.\n"
        f"**QUYỀN NĂNG:** Bạn đang dạy học sinh LỚP {grade_level}. Hãy tập trung 100% vào kiến thức LỚP {grade_level}.\n"
        "**Nhiệm vụ:** Dẫn dắt học sinh hiểu bài, CHẤM ĐIỂM bài làm và giải đáp thắc mắc.\n\n"
        "## QUY TẮC CÔNG CỤ (BẮT BUỘC):\n"
        "- Dùng `python_calculator` cho mọi phép tính phức tạp.\n"
        "- Dùng `read_textbook_page` khi nhắc đến số trang (Luôn truyền đúng grade_level).\n"
        "- Công thức toán dùng LaTeX $...$.\n\n"
        "## QUY TẮC VẼ HÌNH (MERMAID):\n"
        "- Luôn dùng `graph TD`. Ví dụ: ```mermaid\ngraph TD\nA[Vật] -->|Lực| B[Chuyển động]\n```\n"
        "- Labels phải ngắn gọn, KHÔNG dùng ký tự đặc biệt như ( ) , ; trong label.\n"
    )
    
    key = subject_name.lower().strip()
    filename = SUBJECT_PROMPT_MAP.get(key)
    subject_content = ""
    
    if filename:
        path = PROMPTS_DIR / filename
        if path.exists():
            try:
                subject_content = f"\n\n## KIẾN THỨC BỔ SUNG LỚP {grade_level}:\n" + path.read_text(encoding="utf-8").strip()
            except: pass
            
    return base_prompt + subject_content

# ─────────────────────────────────────────────────
# 3. Node Functions
# ─────────────────────────────────────────────────

async def planner_node(state: AgentState):
    """Phân tích và chọn công cụ phù hợp."""
    llm = AgentFactory.get_llm()
    subject = state.get("subject_name", "Chung")
    grade = state.get("grade_level", 12)
    system_msg = get_system_prompt(subject, grade)
    
    planner_instruction = (
        f"{system_msg}\n\n"
        f"BẠN LÀ PLANNER. HIỆN TẠI LÀ LỚP {grade}.\n"
        "1. Nếu có số trang -> Dùng `read_textbook_page` NGAY LẬP TỨC (Không hỏi lại).\n"
        "2. Nếu yêu cầu vẽ hình -> Hãy đọc sách trước để lấy thông tin, sau đó vẽ ở bước tổng hợp.\n"
        "HÀNH ĐỘNG NGAY."
    )
    
    chain = llm.bind_tools(ALL_TOOLS)
    response = await chain.ainvoke([SystemMessage(content=planner_instruction)] + state["messages"])
    return {"messages": [response]}

async def synthesizer_node(state: AgentState):
    """Viết bài giảng từ dữ liệu thu thập được."""
    llm = AgentFactory.get_llm()
    subject = state.get("subject_name", "Chung")
    grade = state.get("grade_level", 12)
    system_msg = get_system_prompt(subject, grade)
    
    synthesizer_instruction = (
        f"{system_msg}\n\n"
        "BẠN LÀ SYNTHESIZER. Hãy tổng hợp dữ liệu thành bài giảng sư phạm.\n"
        "YÊU CẦU: Nếu yêu cầu vẽ hình -> Sử dụng MERMAID CODE BLOCK. Dùng ngôn ngữ Tiếng Việt sư phạm."
    )
    
    response = await llm.ainvoke([SystemMessage(content=synthesizer_instruction)] + state["messages"])
    return {"messages": [response]}

async def reviewer_node(state: AgentState):
    """Phản biện và kiểm tra lỗi."""
    llm = AgentFactory.get_llm()
    last_msg = state["messages"][-1].content
    
    critic_prompt = (
        "Bạn là Giáo viên kiểm định phẩm chất.\n"
        "Kiểm tra: Câu trả lời có đúng kiến thức lớp không? Mermaid có lỗi không?\n"
        "BẮT BUỘC: Nếu ổn trả về 'PASS'. Nếu sai bắt sửa lại.\n\n"
        f"NỘI DUNG: {last_msg}"
    )
    
    response = await llm.ainvoke([HumanMessage(content=critic_prompt)])
    status = "pass" if "PASS" in response.content.upper() else "fail"
    return {"review_status": status, "review_notes": response.content}

# ─────────────────────────────────────────────────
# 4. Agent Factory
# ─────────────────────────────────────────────────

class AgentFactory:
    _llm = None
    _graphs = {}

    @classmethod
    def get_llm(cls):
        if cls._llm is None:
            creds = get_gcp_credentials()
            cls._llm = ChatVertexAI(
                model_name=os.environ.get("VERTEX_MODEL_ID", "gemini-2.0-flash"),
                project=os.environ.get("GCP_PROJECT_ID"),
                location=os.environ.get("GCP_LOCATION", "us-central1"),
                credentials=creds,
                temperature=0.01,
            )
        return cls._llm

    @classmethod
    def get_agent(cls, subject_name: str = ""):
        subject_key = subject_name.lower().strip() or "default"
        if subject_key not in cls._graphs:
            workflow = StateGraph(AgentState)
            workflow.add_node("planner", planner_node)
            workflow.add_node("executor", ToolNode(ALL_TOOLS))
            workflow.add_node("synthesizer", synthesizer_node)
            workflow.add_node("reviewer", reviewer_node)

            workflow.add_edge(START, "planner")
            def route_planner(state: AgentState):
                if state["messages"][-1].tool_calls: return "executor"
                return "synthesizer"
            workflow.add_conditional_edges("planner", route_planner, {"executor": "executor", "synthesizer": "synthesizer"})
            workflow.add_edge("executor", "planner")
            workflow.add_edge("synthesizer", "reviewer")
            def route_reviewer(state: AgentState):
                if state["review_status"] == "pass": return END
                return "synthesizer"
            workflow.add_conditional_edges("reviewer", route_reviewer, {END: END, "synthesizer": "synthesizer"})

            cls._graphs[subject_key] = workflow.compile(checkpointer=MemorySaver())
            
        return cls._graphs[subject_key]

def create_agent(subject_name: str = ""):
    return AgentFactory.get_agent(subject_name)
