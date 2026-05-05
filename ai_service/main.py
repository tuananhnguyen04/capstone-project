"""
main.py — Điểm vào (Entry Point) của AI Service.
"""

import os
import json
import asyncio
import httpx
from pathlib import Path
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from pdf_extractor import extract_toc_from_pdf, extract_pages_content

# Load environment variables
load_dotenv(override=True)

from agent import AgentFactory
from langchain_core.messages import HumanMessage, AIMessage

# Initialize LLM early
_llm_ready = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Khởi tạo tài nguyên khi app start."""
    global _llm_ready
    try:
        AgentFactory.get_llm()
        _llm_ready = True
        print("✅ [AI Service] Gemini LLM đã sẵn sàng.")
    except Exception as e:
        print(f"❌ [AI Service] Lỗi khởi tạo LLM: {e}")
    yield

app = FastAPI(lifespan=lifespan, title="EduTutor AI Service")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Key Middleware
AI_SERVICE_KEY = os.environ.get("AI_SERVICE_KEY", "dev-ai-key-edututor-2024")

@app.middleware("http")
async def api_key_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/") and request.method != "OPTIONS":
        key = request.headers.get("X-AI-Service-Key", "")
        if key != AI_SERVICE_KEY:
            return JSONResponse(
                status_code=401,
                content={"detail": "Unauthorized: Invalid or missing API key."}
            )
    return await call_next(request)

# ─────────────────────────────────────────────────
# Endpoint 1: Chat Streaming (Agentic Loop)
# ─────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    thread_id: str = None
    ai_preferences: str = ""
    chat_history: list = []
    subject_name: str = "Chung" # Thêm để AI biết đang học môn nào
    subject_id: int = None
    grade_level: int = 10
    image_data: str = None # Base64 data URL

def _format_sse(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

@app.post("/api/v1/chat")
async def chat_endpoint(request: ChatRequest):
    if not _llm_ready:
        raise HTTPException(status_code=503, detail="AI Service is starting up...")

    async def event_generator():
        try:
            # Lấy đồ thị agent (Multi-Agent StateGraph)
            agent_graph = AgentFactory.get_agent(request.subject_name)
            
            # Cấu hình bộ nhớ phiên học (Thread ID)
            # Điều này giúp AI nhớ hội thoại mà không cần gửi lại toàn bộ history
            thread_id = request.thread_id or f"user_subject_{request.subject_id or 'default'}"
            config = {"configurable": {"thread_id": thread_id}}

            # Chuẩn bị tin nhắn hiện tại
            if request.image_data:
                user_content = [
                    {"type": "text", "text": request.message},
                    {"type": "image_url", "image_url": {"url": request.image_data}}
                ]
                current_message = HumanMessage(content=user_content)
            else:
                current_message = HumanMessage(content=request.message)

            # Thực thi đồ thị dưới dạng stream
            async for event in agent_graph.astream_events(
                {
                    "messages": [current_message], 
                    "subject_name": request.subject_name,
                    "grade_level": request.grade_level,  # TRUYỀN THÊM THÔNG TIN LỚP
                    "ai_preferences": request.ai_preferences
                },
                config=config,
                version="v1"
            ):
                event_type = event["event"]

                # 1. Stream nội dung từ AI (Lọc bỏ Reviewer)
                if event_type == "on_chat_model_stream":
                    if not event or not isinstance(event, dict): continue
                    
                    # Lấy tên node hiện tại từ metadata
                    node_name = event.get("metadata", {}).get("langgraph_node", "")
                    
                    # Chỉ cho phép stream từ Planner và Synthesizer
                    if node_name != "reviewer":
                        chunk = event.get("data", {}).get("chunk", {})
                        if chunk:
                            content = getattr(chunk, "content", "") or ""
                            if content:
                                yield _format_sse({"type": "token", "content": content})

                # 2. Thông báo khi các Tool đang chạy
                elif event_type == "on_tool_start":
                    tool_name = event.get("name", "")
                    status_text = "Đang tính toán..." if tool_name == "python_calculator" else f"Đang tra cứu: {tool_name}..."
                    yield _format_sse({"type": "tool_start", "content": status_text})

                # 3. Thông báo khi Reviewer đang phản biện (Elite Feature)
                elif event_type == "on_chain_start" and event.get("name") == "reviewer":
                    yield _format_sse({"type": "tool_start", "content": "🔍 Đang kiểm tra độ chính xác..."})

                # 4. Phát hiện và gửi Trích dẫn (Citations)
                elif event_type == "on_chain_end" and event.get("name") == "synthesizer":
                    citations = event.get("data", {}).get("output", {}).get("citations", [])
                    if citations:
                        yield _format_sse({"type": "citations", "content": citations})
                
                # 5. Thông báo Ý định (Intent) ngay khi Planner hoàn tất
                elif event_type == "on_chain_end" and event.get("name") == "planner":
                    intent = event.get("data", {}).get("output", {}).get("intent", "EXPLAIN")
                    yield _format_sse({"type": "intent", "content": intent})

            yield _format_sse({"type": "done", "content": ""})

        except Exception as exc:
            print(f"❌ [Chat Error]: {exc}")
            yield _format_sse({"type": "error", "content": str(exc)})

    return StreamingResponse(event_generator(), media_type="text/event-stream")

# ─────────────────────────────────────────────────
# Endpoint 2: Generate Granular AI Quiz
# ─────────────────────────────────────────────────

class QuizGenerateRequest(BaseModel):
    subject_name: str
    grade_level: int = 10
    chapter_title: str
    num_questions: int = 5
    lesson_id: int = None

from pydantic import BaseModel, Field
from typing import List

class QuizQuestion(BaseModel):
    question: str = Field(..., description="Nội dung câu hỏi")
    options: List[str] = Field(..., description="Danh sách 4 lựa chọn")
    correct_index: int = Field(..., description="Chỉ số đáp án đúng (0-3)")
    explanation: str = Field(..., description="Giải thích chi tiết lý do đáp án đó đúng")

class QuizResponse(BaseModel):
    questions: List[QuizQuestion]

@app.post("/api/v1/generate-quiz")
async def generate_quiz(request: QuizGenerateRequest):
    llm = AgentFactory.get_llm()
    lesson_content = ""
    target_topic = request.chapter_title

    # 1. RAG Logic (Giữ nguyên phần đọc PDF)
    if request.lesson_id:
        try:
            backend_url = os.environ.get("DJANGO_BACKEND_URL", "http://backend:8000")
            async with httpx.AsyncClient() as client:
                resp = await client.get(f"{backend_url}/api/curriculum/lessons/{request.lesson_id}/", timeout=10)
                if resp.status_code == 200:
                    lesson_data = resp.json()
                    raw_content = lesson_data.get("content", "")
                    
                    import re
                    page_match = re.search(r'\[PAGE_START:(\d+)\]', raw_content)
                    page_start = int(page_match.group(1)) if page_match else 0
                    
                    media_path = Path("/app/media/books/pdfs")
                    prefix_map = {"toán": "Toan", "vật lý": "Ly", "hóa học": "Hoa", "địa lý": "Dia", "lịch sử": "Su", "gdcd": "GDCD"}
                    prefix = prefix_map.get(request.subject_name.lower(), "Toan")
                    
                    matches = list(media_path.glob(f"{prefix}_{request.grade_level}*.pdf"))
                    if matches:
                        pdf_file = str(matches[0])
                        lesson_content = await extract_pages_content(pdf_file, page_start, page_start + 2)
                        target_topic = lesson_data['title']
        except Exception as e:
            print(f"⚠️ RAG failed: {e}")

    # 2. Xây dựng Prompt Dynamic dựa trên môn học
    custom_context = getattr(request, 'context', '')
    
    # Định nghĩa phong cách riêng cho từng nhóm môn
    subject_instructions = ""
    sub_name = request.subject_name.lower()
    
    if any(m in sub_name for m in ["toán", "vật lý", "hóa học"]):
        subject_instructions = (
            "PHONG CÁCH TỰ NHIÊN: Tập trung vào tính toán, công thức và suy luận logic.\n"
            "- Công thức BẮT BUỘC dùng LaTeX ($...$).\n"
            "- Giải thích phải có các bước biến đổi toán học/vật lý/hóa học rõ ràng.\n"
            "- Tránh các câu hỏi lý thuyết suông hoặc hỏi về lệnh phần mềm."
        )
    elif any(m in sub_name for m in ["lịch sử", "địa lý"]):
        subject_instructions = (
            "PHONG CÁCH XÃ HỘI: Tập trung vào sự kiện, mốc thời gian, nguyên nhân và bản chất vấn đề.\n"
            "- Câu hỏi phải yêu cầu học sinh phân tích thay vì chỉ nhớ máy móc.\n"
            "- Giải thích phải liên kết các sự kiện/hiện tượng theo logic thực tế."
        )
    elif "giáo dục công dân" in sub_name or "gdcd" in sub_name:
        subject_instructions = (
            "PHONG CÁCH TÌNH HUỐNG: Tập trung vào các câu chuyện thực tế (Case study).\n"
            "- Ưu tiên các câu hỏi về hành vi, đạo đức và áp dụng quy định pháp luật.\n"
            "- Giải thích phải nêu rõ hành vi đó đúng hay sai theo quy định nào."
        )
    else:
        subject_instructions = "Hãy soạn câu hỏi chuẩn sư phạm, bám sát nội dung cung cấp."

    prompt_text = (
        f"BẠN LÀ CHUYÊN GIA BIÊN SOẠN ĐỀ THI CỦA BỘ GIÁO DỤC VIỆT NAM.\n"
        f"DỰA VÀO NỘI DUNG SÁCH GIÁO KHOA SAU ĐÂY:\n"
        f"--- NỘI DUNG SÁCH ---\n"
        f"{custom_context if custom_context else lesson_content}\n"
        f"--- KẾT THÚC ---\n\n"
        f"YÊU CẦU: Soạn {request.num_questions} câu hỏi cho bài: \"{target_topic}\" (Lớp {request.grade_level}).\n"
        f"{subject_instructions}\n"
        "ĐẢM BẢO: Câu hỏi sâu sắc, ngôn ngữ chuyên nghiệp, giải thích chi tiết và có tâm."
    )

    try:
        # Ép mô hình trả về đúng cấu trúc QuizResponse
        structured_llm = llm.with_structured_output(QuizResponse)
        result = await asyncio.to_thread(structured_llm.invoke, prompt_text)
        
        # Sử dụng model_dump() (Pydantic v2) để đảm bảo JSON serializable
        questions_list = []
        for q in result.questions:
            questions_list.append({
                "question": q.question,
                "options": q.options,
                "correct_index": q.correct_index,
                "explanation": q.explanation
            })
            
        return {"questions": questions_list, "count": len(questions_list)}
    except Exception as e:
        print(f"❌ [Quiz Structured Error]: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ─────────────────────────────────────────────────
# Endpoint 3: Generate Diagnostic Pre-Test
# ─────────────────────────────────────────────────

class PreTestGenerateRequest(BaseModel):
    subject_name: str
    grade_level: int = 10
    num_questions: int = 10

class PreTestQuestion(BaseModel):
    question: str
    options: List[str]
    correct_index: int
    explanation: str
    chapter_title: str # Bắt buộc để biết câu hỏi thuộc chương nào

class PreTestResponse(BaseModel):
    questions: List[PreTestQuestion]

@app.post("/api/v1/generate-pretest")
async def generate_pretest(request: PreTestGenerateRequest):
    llm = AgentFactory.get_llm()
    prompt_text = (
        f"Bạn là chuyên gia khảo thí môn {request.subject_name} lớp {request.grade_level} tại Việt Nam.\n"
        f"Hãy soạn một bài kiểm tra đầu vào (Pre-test) gồm đúng {request.num_questions} câu hỏi.\n"
        "Các câu hỏi phải bao phủ nhiều chương/chủ đề khác nhau của chương trình học.\n"
        "Mọi công thức toán học BẮT BUỘC phải bọc trong cặp dấu $...$.\n"
        "Ghi rõ 'chapter_title' cho từng câu hỏi."
    )

    try:
        structured_llm = llm.with_structured_output(PreTestResponse)
        result = await asyncio.to_thread(structured_llm.invoke, prompt_text)
        
        return {"questions": [q.model_dump() for q in result.questions]}
    except Exception as e:
        print(f"❌ [PreTest Gen Error]: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ─────────────────────────────────────────────────
# Endpoint 4: Evaluate Pre-Test Results
# ─────────────────────────────────────────────────

class PreTestEvaluateRequest(BaseModel):
    user_id: int
    subject_id: int
    subject_name: str
    grade_level: int
    score: float
    wrong_chapters: List[str]
    chapter_scores: dict = {}

@app.post("/api/v1/evaluate-pretest")
async def evaluate_pretest(request: PreTestEvaluateRequest):
    llm = AgentFactory.get_llm()
    
    prompt_text = (
        f"Học sinh lớp {request.grade_level} vừa hoàn thành bài test đầu vào môn {request.subject_name}.\n"
        f"Điểm số: {request.score}/100.\n"
        f"Các chương yếu (làm sai nhiều): {', '.join(request.wrong_chapters)}.\n"
        f"Chi tiết điểm từng chương: {json.dumps(request.chapter_scores)}.\n"
        "Hãy phân tích và đưa ra 1 trong 3 chiến lược học tập: 'foundation' (yếu), 'standard' (trung bình), 'advanced' (giỏi).\n"
        "Kèm theo một đoạn phản hồi ngắn gọn, khích lệ cho học sinh.\n"
        "Yêu cầu trả về định dạng JSON: {\"strategy\": \"...\", \"feedback\": \"...\"}"
    )

    try:
        # Sử dụng JSON mode hoặc đơn giản là invoke rồi parse
        resp = await asyncio.to_thread(llm.invoke, prompt_text)
        content = resp.content
        
        # Parse JSON từ content (AI thường trả về markdown code block)
        import re
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
        else:
            # Fallback nếu không có JSON
            data = {"strategy": "standard", "feedback": "AI đã ghi nhận kết quả của bạn."}

        # ── QUAN TRỌNG: Gọi ngược về Backend để tạo Learning Path ──
        backend_url = os.environ.get("DJANGO_BACKEND_URL", "http://backend:8000")
        internal_key = os.environ.get("INTERNAL_API_KEY", "internal-service-key-2024")
        
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{backend_url}/api/internal/create-learning-path/",
                json={
                    "user_id": request.user_id,
                    "subject_id": request.subject_id,
                    "score": request.score,
                    "strategy": data.get("strategy", "standard"),
                    "ai_feedback": data.get("feedback", ""),
                    "wrong_chapters": request.wrong_chapters,
                    "chapter_scores": request.chapter_scores
                },
                headers={"X-Internal-Key": internal_key},
                timeout=30.0
            )

        return {"status": "ok", "analysis": data}
    except Exception as e:
        print(f"❌ [PreTest Eval Error]: {e}")
        return {"status": "error", "message": str(e)}

class ExtractTocRequest(BaseModel):
    pdf_path: str = Field(..., description="Đường dẫn file PDF trong container")

@app.post("/api/v1/extract-toc")
async def extract_toc_endpoint(request: ExtractTocRequest):
    try:
        data = await extract_toc_from_pdf(request.pdf_path)
        if data is None:
            raise HTTPException(status_code=400, detail="Không thể trích xuất mục lục.")
        return {"status": "success", "chapters": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class ExtractPagesRequest(BaseModel):
    pdf_path: str = Field(..., description="Đường dẫn file PDF")
    start_page: int
    end_page: int

@app.post("/api/v1/extract-pages")
async def extract_pages_endpoint(request: ExtractPagesRequest):
    try:
        content = await extract_pages_content(request.pdf_path, request.start_page, request.end_page)
        if content is None:
            raise HTTPException(status_code=400, detail="Không thể đọc được trang sách.")
        return {"status": "success", "content": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
