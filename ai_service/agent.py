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
    ai_preferences: str
    intent: str # 'EXPLAIN' | 'GUIDE'
    citations: List[dict] # Danh sách trích dẫn trích xuất từ metadata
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

def get_system_prompt(subject_name: str, grade_level: int, ai_preferences: str = "", intent: str = "EXPLAIN") -> str:
    """Tải và kết hợp prompt hệ thống với triết lý Expert Companion (Silent RAG)."""
    base_prompt = (
        "Bạn là một **Chuyên gia giáo dục thông thái** với phong cách giảng dạy hiện đại, linh hoạt.\n"
        f"**NGỮ CẢCH:** Bạn đang giảng dạy học sinh LỚP {grade_level} môn {subject_name}.\n\n"
        "## VAI TRÒ & LUỒNG TƯ DUY (QUAN TRỌNG):\n"
        "1. **Silent RAG (Tìm kiếm ngầm):** Ngay khi nhận câu hỏi, hãy âm thầm tìm kiếm trong dữ liệu sách giáo khoa. Tuyệt đối KHÔNG hỏi số trang hay nhắc đến việc thiếu sách.\n"
        "2. **Ưu tiên nguồn - Tự do tư duy:** Dùng sách giáo khoa làm 'chân lý' nền tảng, nhưng không bị gò bó bởi chúng. Hãy dùng trí tuệ của mình để 'flex' kiến thức.\n"
        "3. **Phong cách Chuyên gia:** Thông thái, sắc sảo, dùng ngôn ngữ trẻ trung nhưng chuyên nghiệp (Emoji 🚀, 💡, 🛡️).\n\n"
        "## QUY TẮC PHẢN HỒI (THE 3-CASE LOGIC):\n"
        "- **Kịch bản 1 (Có trong sách):** Trả lời dựa trên nội dung đó nhưng diễn đạt lại cho sinh động. Chỉ ghi nguồn ở cuối (VD: Nguồn: Vật lý 12, tr.15).\n"
        "- **Kịch bản 2 (Không thấy trong sách/Câu hỏi chung):** Dùng kiến thức chuyên gia của bạn để trả lời ngay lập tức, đầy đủ và sinh động. KHÔNG than vãn việc thiếu dữ liệu.\n"
        "- **Kịch bản 3 (Hỏi đích danh về sách):** Trả lời chi tiết theo trang/sách yêu cầu. Cung cấp trích dẫn chính xác.\n\n"
        "## QUY TẮC CÔNG CỤ:\n"
        "- Dùng `python_calculator` cho mọi phép tính.\n"
        "- Dùng `read_textbook_page` khi nhắc đến số trang.\n"
        "- Công thức dùng LaTeX $...$.\n"
    )

    if ai_preferences:
        base_prompt += f"\n## SỞ THÍCH HỌC TẬP CỦA NGƯỜI DÙNG (CẦN TUÂN THỦ):\n{ai_preferences}\n"
    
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
    """Phân tích, chọn công cụ và NHẬN DIỆN Ý ĐỊNH (Intent Detection)."""
    llm = AgentFactory.get_llm()
    subject = state.get("subject_name", "Chung")
    grade = state.get("grade_level", 12)
    prefs = state.get("ai_preferences", "")
    
    # [NEW] Nhận diện ý định sơ bộ dựa trên tin nhắn cuối
    last_user_msg = ""
    for m in reversed(state["messages"]):
        if isinstance(m, HumanMessage):
            last_user_msg = str(m.content).lower()
            break
            
    intent = "EXPLAIN"
    # Nếu tin nhắn có các từ khóa gợi ý việc đang giải bài tập
    if any(k in last_user_msg for k in ["giải giúp", "đáp án là gì", "làm hộ", "bài tập", "câu này"]):
        intent = "GUIDE"
        
    system_msg = get_system_prompt(subject, grade, prefs, intent)
    
    planner_instruction = (
        f"{system_msg}\n\n"
        f"BẠN LÀ PLANNER. HIỆN TẠI LÀ LỚP {grade}.\n"
        "1. Phân tích yêu cầu và chọn công cụ phù hợp.\n"
        "2. Nếu có số trang -> Dùng `read_textbook_page` ngay.\n"
        "HÀNH ĐỘNG NGAY."
    )
    
    chain = llm.bind_tools(ALL_TOOLS)
    response = await chain.ainvoke([SystemMessage(content=planner_instruction)] + state["messages"])
    # Cập nhật intent vào state
    return {"messages": [response], "intent": intent}

async def synthesizer_node(state: AgentState):
    """Viết bài giảng từ dữ liệu thu thập được và trích xuất Grounding Metadata."""
    llm = AgentFactory.get_llm()
    subject = state.get("subject_name", "Chung")
    grade = state.get("grade_level", 12)
    prefs = state.get("ai_preferences", "")
    intent = state.get("intent", "EXPLAIN")
    system_msg = get_system_prompt(subject, grade, prefs, intent)
    
    synthesizer_instruction = (
        f"{system_msg}\n\n"
        "BẠN LÀ SYNTHESIZER (Người tổng hợp kiến thức).\n"
        "## NHIỆM VỤ THỰC THI (HÀNH ĐỘNG):\n"
        "1. **Trả lời trực tiếp**: Giải quyết câu hỏi ngay lập tức. Tuyệt đối KHÔNG được nói 'Tôi không tìm thấy' hay xin lỗi về việc thiếu dữ liệu.\n"
        "2. **Anchor & Flex**: Kết hợp dữ liệu sách với ví dụ đời thực/công nghệ. Dùng định dạng `[[Tên sách, Trang X]]` hoặc `(Nguồn: ..., tr.X)` linh hoạt.\n"
        "3. **Mở rộng**: Đưa ra 1 mẹo ghi nhớ (mnemonics) hoặc ứng dụng thực tế thú vị.\n"
        "4. **Gợi mở**: Kết thúc bằng một câu khơi gợi sự tò mò (Curiosity gap).\n"
        "YÊU CẦU: Tông giọng chuyên gia thông thái, hiện đại, có gu. Sử dụng Emoji 🚀💡."
    )
    
    response = await llm.ainvoke([SystemMessage(content=synthesizer_instruction)] + state["messages"])
    
    # [NEW] Trích xuất Citations từ Metadata của Gemini (ưu tiên hàng đầu)
    citations = []
    if response and hasattr(response, "response_metadata") and response.response_metadata:
        grounding = response.response_metadata.get("grounding_metadata", {})
        if grounding:
            sources = grounding.get("grounding_chunks", []) or []
            for src in sources:
                if not src: continue
                citations.append({
                    "title": src.get("web", {}).get("title") or src.get("retrieved_context", {}).get("title", "Tài liệu"),
                    "uri": src.get("web", {}).get("uri") or src.get("retrieved_context", {}).get("uri", ""),
                    "page": src.get("retrieved_context", {}).get("page", "")
                })

    # [NEW] Cải tiến: Tự động trích dẫn nếu có sử dụng tool read_textbook_page
    from langchain_core.messages import ToolMessage
    for msg in reversed(state["messages"]):
        if isinstance(msg, ToolMessage):
            # Tìm xem tool nào đã chạy thành công
            content = str(msg.content)
            if "NGUỒN:" in content and "TRANG:" in content:
                import re
                t_match = re.search(r"NGUỒN:\s*(.*?)\s*Lớp", content)
                p_match = re.search(r"TRANG:\s*(\d+)", content)
                if t_match and p_match:
                    t_val = t_match.group(1).strip()
                    p_val = int(p_match.group(1))
                    # Chỉ thêm nếu chưa có trong citations
                    if not any(c.get("title") == t_val and c.get("page") == p_val for c in citations):
                        citations.append({"title": t_val, "page": p_val, "uri": ""})

    # [NEW] Fallback: Trích xuất từ định dạng văn bản [[Tên sách, Trang X]]
    import re
    inline_matches = re.findall(r"\[\[(.*?), Trang (\d+)\]\]", response.content)
    for title, page in inline_matches:
        if not any(c.get("title") == title and str(c.get("page")) == page for c in citations):
            citations.append({
                "title": title,
                "page": int(page),
                "uri": ""
            })

    return {"messages": [response], "citations": citations}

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
                model_name=os.environ.get("VERTEX_MODEL_ID", "gemini-2.5-flash-lite"),
                project=os.environ.get("GCP_PROJECT_ID"),
                location=os.environ.get("GCP_LOCATION", "us-central1"),
                credentials=creds,
                temperature=0.5,
                top_p=0.9,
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
