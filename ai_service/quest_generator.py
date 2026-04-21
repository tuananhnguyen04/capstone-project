import os
import random
import json
import asyncio
import httpx
from pathlib import Path
from pdf_extractor import extract_pages_content
from agent import AgentFactory
from langchain_core.messages import SystemMessage, HumanMessage

# Cấu hình đường dẫn và URL
BACKEND_URL = os.environ.get("DJANGO_BACKEND_URL", "http://localhost:8000")
# Trong Docker, media được mount vào /app/media
BOOKS_PATH = Path(os.environ.get("BOOKS_PATH", "/app/media/books/pdfs"))

SUBJECT_LIST = ["Toan", "Ly", "Hoa", "Sinh", "Su", "Dia", "GDCD"]

async def generate_single_quest(grade_level: int, subject: str = None):
    """Tạo một thử thách hàng ngày cho một khối lớp và môn học cụ thể."""
    if not subject:
        subject = random.choice(SUBJECT_LIST)
        
    page_num = random.randint(20, 150)  # Chọn trang ngẫu nhiên trong khoảng kiến thức chính
    
    # Tìm file PDF tương ứng
    # Map tên môn học sang tên file sách (Toán học -> Toan, Vật lý -> Ly, Hóa học -> Hoa)
    subject_map = {
        "Toán học": "Toan",
        "Vật lý": "Ly",
        "Hóa học": "Hoa",
        "Toan": "Toan",
        "Ly": "Ly",
        "Hoa": "Hoa"
    }
    
    file_prefix = subject_map.get(subject, subject)
    search_pattern = f"{file_prefix}_{grade_level}*.pdf"
    matches = list(BOOKS_PATH.glob(search_pattern))
    
    if not matches:
        print(f"⚠️ Không tìm thấy sách cho môn {subject} lớp {grade_level}")
        return None
        
    pdf_path = str(matches[0])
    
    # 1. Trích xuất nội dung trang sách
    print(f"📖 Đang đọc {subject} lớp {grade_level}, trang {page_num}...")
    content = await extract_pages_content(pdf_path, page_num - 1, page_num - 1, fast_mode=False)
    
    if not content:
        return None
        
    # 2. Yêu cầu Gemini tạo câu hỏi
    llm = AgentFactory.get_llm()
    prompt = (
        "Bạn là chuyên gia soạn thảo đề thi THPT Quốc gia.\n"
        "Dựa trên nội dung sách giáo khoa sau đây, hãy tạo 1 CÂU HỎI TRẮC NGHIỆM THÚ VỊ.\n"
        "Yêu cầu:\n"
        "- Câu hỏi mang tính ứng dụng hoặc kích thích tư duy.\n"
        "- Có 4 đáp án A, B, C, D.\n"
        "- Có lời giải thích ngắn gọn, sư phạm.\n"
        "- Trả về định dạng JSON sau:\n"
        "{\n"
        "  \"title\": \"Thử thách {Môn học} - {Tiêu đề ngắn}\",\n"
        "  \"question_text\": \"...\",\n"
        "  \"options\": {\"A\": \"...\", \"B\": \"...\", \"C\": \"...\", \"D\": \"...\"},\n"
        "  \"correct_answer\": \"X\",\n"
        "  \"explanation\": \"...\"\n"
        "}\n\n"
        "NỘI DUNG SÁCH:\n"
        f"{content}"
    )
    
    print(f"🤖 Đang yêu cầu AI tạo câu hỏi cho lớp {grade_level}...")
    response = await llm.ainvoke([SystemMessage(content="Trả về JSON nguyên bản, không dùng markdown block."), HumanMessage(content=prompt)])
    
    try:
        # Clean response if LLM included markdown blocks
        raw_text = response.content.replace("```json", "").replace("```", "").strip()
        quest_data = json.loads(raw_text)
        quest_data["grade_level"] = grade_level
        return quest_data
    except Exception as e:
        print(f"❌ Lỗi xử lý JSON của AI: {e}")
        return None

async def sync_to_backend(quest_data, subject_id: int):
    """Gửi nhiệm vụ về Backend Django."""
    if not quest_data: return
    
    # Chuẩn bị dữ liệu để nạp
    payload = {
        "title": quest_data["title"],
        "question_text": quest_data["question_text"],
        "options": quest_data["options"],
        "correct_answer": quest_data["correct_answer"],
        "explanation": quest_data["explanation"],
        "grade_level": quest_data["grade_level"],
        "subject": subject_id
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            url = f"{BACKEND_URL}/api/gamification/daily-quest/"
            print(f"🚀 Đang nạp nhiệm vụ vào hệ thống: {payload['title']}")
            response = await client.post(url, json=payload)
            if response.status_code in [200, 201]:
                print(f"✅ Đồng bộ thành công môn học ID: {subject_id}")
            else:
                print(f"❌ Lỗi đồng bộ ({response.status_code}): {response.text}")
        except Exception as e:
            print(f"❌ Lỗi kết nối khi đồng bộ: {e}")

async def main():
    print("🌟 KHỞI ĐỘNG BỘ TẠO THỬ THÁCH HÀNG NGÀY (KNOWLEDGE QUEST) 🌟")
    
    # Lấy danh sách môn học từ backend để có ID chính xác
    # Ở đây ta giả định Mapping ID cố định cho test hoặc gọi API fetch subjects
    # Toán (22), Lý (21), Hóa (24) - Dựa trên kết quả run shell trước đó
    subject_map = {
        "Toán học": 22,
        "Vật lý": 21,
        "Hóa học": 24
    }
    
    grade = 12
    for sub_name, sub_id in subject_map.items():
        print(f"\n--- Bắt đầu tạo thử thách cho {sub_name} ---")
        quest = await generate_single_quest(grade, sub_name)
        if quest:
            await sync_to_backend(quest, sub_id)
        else:
            print(f"⚠️ Bỏ qua {sub_name} do không có dữ liệu.")

if __name__ == "__main__":
    asyncio.run(main())
