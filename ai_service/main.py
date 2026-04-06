"""
main.py — Điểm vào (Entry Point) của AI Service.

Đây là trái tim của toàn bộ microservice. File này:
1. Khởi tạo ứng dụng FastAPI.
2. Chạy AgentExecutor một lần duy nhất khi app start (lifespan).
3. Định nghĩa endpoint POST /api/v1/chat để nhận câu hỏi từ Angular.
4. Thực hiện toàn bộ Agentic Loop (Bước 2–6 theo architecture).
5. Stream token từng chữ một về Angular Frontend.

Sơ đồ luồng chính:
Angular → POST /api/v1/chat → AgentExecutor (LangChain)
    → Gemini suy nghĩ → Gọi Tool → Django Backend
    → Gemini tổng hợp → StreamingResponse → Angular
"""

import os
import json
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv(override=True)

from agent import create_agent

# ─────────────────────────────────────────────────
# Khởi tạo Agent một lần duy nhất khi app start
# ─────────────────────────────────────────────────
# ─────────────────────────────────────────────────
# Khởi tạo LLM một lần duy nhất khi app start
# ─────────────────────────────────────────────────
_agent_cache: dict = {}  # Cache agent theo môn học để tránh khởi tạo lại
_llm_ready = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event: chạy code khi app bắt đầu và khi tắt.
    Khởi tạo agent mặc định để kiểm tra kết nối Vertex AI.
    """
    global _llm_ready
    print("[AI Service] Initializing AI Agent with Vertex AI...")
    try:
        # Tạo agent mặc định để warm up kết nối
        _agent_cache[""] = create_agent("")
        _llm_ready = True
        print("[AI Service] AI Agent is ready!")
    except Exception as e:
        print(f"[AI Service] Error initializing Agent: {e}")
        _llm_ready = False
    yield
    print("[AI Service] Stopping AI Service...")


# ─────────────────────────────────────────────────
# FastAPI Application
# ─────────────────────────────────────────────────
app = FastAPI(
    title="EduTutor AI Service",
    description="Microservice xử lý Agentic Workflow cho Gia sư AI",
    version="1.0.0",
    lifespan=lifespan
)

# Cho phép Angular (localhost:4200) gọi API này
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200",
        os.environ.get("FRONTEND_URL", "")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────
# [FIX #2] Simple API Key Security Middleware
# Bảo vệ các endpoint /api/ khỏi truy cập trái phép
# ─────────────────────────────────────────────────
from fastapi import Request
from fastapi.responses import JSONResponse

AI_SERVICE_KEY = os.environ.get("AI_SERVICE_KEY", "dev-ai-key-change-in-production")

@app.middleware("http")
async def api_key_middleware(request: Request, call_next):
    """
    Kiểm tra X-AI-Service-Key header cho tất cả route /api/.
    Bỏ qua request OPTIONS (CORS preflight) để tránh từ chối request từ trình duyệt.
    """
    if request.url.path.startswith("/api/") and request.method != "OPTIONS":
        key = request.headers.get("X-AI-Service-Key", "")
        if key != AI_SERVICE_KEY:
            return JSONResponse(
                status_code=401,
                content={"detail": "Unauthorized: Invalid or missing API key."}
            )
    return await call_next(request)


# ─────────────────────────────────────────────────
# Pydantic Models (Request / Response Schema)
# ─────────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str           # "human" hoặc "ai"
    content: str

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Câu hỏi của học sinh")
    student_id: int = Field(default=0, description="ID học sinh để personalize")
    subject: str = Field(default="", description="Môn học context (Toán, Lý, Hóa...)")
    image_data: str = Field(default="", description="Base64 image upload")
    chat_history: list[ChatMessage] = Field(
        default=[],
        description="Lịch sử hội thoại (tối đa 10 tin nhắn gần nhất)"
    )

class HealthResponse(BaseModel):
    status: str
    agent_ready: bool
    model: str


# ─────────────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Kiểm tra AI Service có đang chạy không — Angular có thể ping endpoint này."""
    return HealthResponse(
        status="ok",
        agent_ready=_llm_ready,
        model=os.environ.get("VERTEX_MODEL_ID", "gemini-2.0-flash")
    )


@app.post("/api/v1/chat")
async def chat(request: ChatRequest):
    """
    Endpoint chính: Nhận câu hỏi từ Angular và stream câu trả lời AI về.

    Quá trình xử lý (Agentic Loop):
    Bước 2: Chuẩn bị Prompt + Chat History + Tools
    Bước 3: Gemini suy nghĩ, quyết định gọi Tool nào
    Bước 4: Tool thực thi (gọi Django backend)
    Bước 5: Gemini tổng hợp câu trả lời cuối cùng
    Bước 6: Stream từng token về Angular
    """
    if not _llm_ready:
        raise HTTPException(
            status_code=503,
            detail="AI Agent chưa sẵn sàng. Vui lòng thử lại sau vài giây."
        )

    # Lấy hoặc tạo agent phù hợp với môn học (cache để tái sử dụng)
    subject_key = request.subject.lower().strip() if request.subject else ""
    if subject_key not in _agent_cache:
        print(f"[AI Service] Creating agent for subject: '{request.subject}'")
        _agent_cache[subject_key] = create_agent(request.subject)
    agent_executor = _agent_cache[subject_key]

    # Chuyển đổi lịch sử chat từ Pydantic sang LangChain Messages
    lc_history = []
    for msg in request.chat_history[-10:]:  # Chỉ giữ 10 tin nhắn gần nhất
        if msg.role == "human":
            lc_history.append(HumanMessage(content=msg.content))
        elif msg.role == "ai":
            lc_history.append(AIMessage(content=msg.content))

    # Thêm context môn học vào câu hỏi nếu học sinh chọn môn
    enriched_input = request.message
    if request.subject:
        enriched_input = f"[Môn học: {request.subject}] {request.message}"

    # Trả về StreamingResponse để Angular nhận từng token một
    return StreamingResponse(
        _stream_agent_response(agent_executor, enriched_input, lc_history, request.student_id, request.image_data),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Tắt buffering cho Nginx nếu dùng
        }
    )


async def _stream_agent_response(
    agent_executor,
    user_input: str,
    chat_history: list,
    student_id: int,
    image_data: str = ""
) -> AsyncIterator[str]:
    """
    Generator async: yield từng chunk dữ liệu về client theo chuẩn SSE.
    Sử dụng LangGraph astream_events API (LangChain 1.x compatible).
    """
    from langchain_core.messages import HumanMessage as HMsg, AIMessage as AMsg

    def _format_sse(data: dict) -> str:
        return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

    # Build messages list for LangGraph
    # Handle multimodal image if exists
    final_content = [{"type": "text", "text": user_input}]
    if image_data:
        # Prepend appropriate mime type if only base64 string is sent
        if not image_data.startswith("data:"):
            # assuming jpeg if no mime is passed
            image_data = f"data:image/jpeg;base64,{image_data}"
        final_content.append({
            "type": "image_url",
            "image_url": {"url": image_data}
        })

    messages = list(chat_history) + [HMsg(content=final_content)]

    try:
        async for event in agent_executor.astream_events(
            {"messages": messages},
            version="v2",
            config={"metadata": {"student_id": student_id}},
        ):
            event_type = event.get("event", "")

            # Stream tokens from the LLM
            if event_type == "on_chat_model_stream":
                chunk = event.get("data", {}).get("chunk", {})
                content = getattr(chunk, "content", "") or ""
                if content:
                    yield _format_sse({"type": "token", "content": content})

            # Notify frontend when a tool is being called
            elif event_type == "on_tool_start":
                tool_name = event.get("name", "")
                tool_display = {
                    "get_lesson_content": "📚 Đang tìm kiếm trong Sách Giáo Khoa...",
                    "check_student_progress": "📊 Đang kiểm tra tiến độ học tập...",
                    "generate_quick_quiz": "📝 Đang soạn bài kiểm tra nhanh...",
                }.get(tool_name, f"🔧 Đang xử lý ({tool_name})...")
                yield _format_sse({"type": "tool_start", "content": tool_display})

        # Signal end of stream
        yield _format_sse({"type": "done", "content": ""})

    except asyncio.CancelledError:
        pass
    except Exception as exc:
        error_msg = str(exc)
        print(f"❌ [AI Service] Lỗi trong Agentic Loop: {error_msg}")
        yield _format_sse({
            "type": "error",
            "content": f"Gia sư AI gặp sự cố kỹ thuật: {error_msg}. Vui lòng thử lại!"
        })
        yield _format_sse({"type": "done", "content": ""})



# ─────────────────────────────────────────────────
# Chạy trực tiếp (chỉ dùng khi debug local)
# ─────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,  # Tự restart khi code thay đổi (chỉ dùng khi dev)
        log_level="info"
    )
