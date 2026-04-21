import os
import base64
import json
import asyncio
from pathlib import Path

# Thêm path để có thể import từ ai_service
import sys
sys.path.append(str(Path(__file__).parent))

import fitz  # PyMuPDF
from langchain_core.messages import HumanMessage
from agent import AgentFactory
import requests

BACKEND_URL = "http://edututor_backend:8000"

async def extract_toc_from_pdf(pdf_path: str):
    """
    Sử dụng Gemini Multimodal để đọc các trang PDF (dạng ảnh) 
    và trích xuất danh sách Chương (Chapter) và Bài học (Lesson).
    """
    print(f"📄 Đang xử lý file: {pdf_path}")
    if not os.path.exists(pdf_path):
        print("❌ File không tồn tại!")
        return None

    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f"❌ Lỗi mở PDF: {e}")
        return None

    # Lấy 15 trang đầu tiên vì mục lục thường nằm ở đầu
    # Lưu ý: Một số sách mục lục ở cuối, nếu cần sẽ lấy thêm trang cuối
    num_pages_to_check = min(15, len(doc))
    content_parts = [{"type": "text", "text": "Bạn là một AI phân tích sách giáo khoa. Hãy xem các trang sách (dạng ảnh) sau đây. Nhiệm vụ của bạn là TÌM MỤC LỤC và trích xuất TOÀN BỘ cấu trúc Chương và Bài học của cuốn sách. Trả về đúng định dạng JSON MẢNG sau, không giải thích thêm: [\n  {\n    \"chapter_title\": \"Chương 1: Mệnh đề toán học\",\n    \"lessons\": [\n      {\"lesson_title\": \"Bài 1: Mệnh đề\", \"page_start\": 4},\n      {\"lesson_title\": \"Bài 2: Tập hợp\", \"page_start\": 10}\n    ]\n  }\n]"}]

    for i in range(num_pages_to_check):
        page = doc.load_page(i)
        # Zoom x1.5 để chữ nét hơn
        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
        img_data = pix.tobytes("png")
        img_b64 = base64.b64encode(img_data).decode("utf-8")
        
        content_parts.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{img_b64}"}
        })
    
    # Kiểm tra thêm 5 trang cuối nếu sách Việt Nam thích để mục lục ở cuối
    if len(doc) > 15:
        for i in range(max(15, len(doc) - 5), len(doc)):
            page = doc.load_page(i)
            pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
            img_data = pix.tobytes("png")
            img_b64 = base64.b64encode(img_data).decode("utf-8")
            content_parts.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{img_b64}"}
            })

    llm = AgentFactory.get_llm()
    msg = HumanMessage(content=content_parts)
    
    print("🤖 Đang gửi hình ảnh cho Gemini quét Mục lục...")
    result = await asyncio.to_thread(llm.invoke, [msg])
    
    raw_text = result.content
    try:
        import re
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', raw_text)
        json_str = json_match.group(1) if json_match else raw_text
        start = json_str.find('[')
        end = json_str.rfind(']')
        if start != -1 and end != -1:
            data = json.loads(json_str[start:end+1])
            return data
        else:
            print("❌ Không tìm thấy JSON hợp lệ.")
            print(raw_text)
            return None
    except Exception as e:
        print(f"❌ Lỗi parse JSON: {e}")
        print("Raw response:")
        print(raw_text)
        return None

async def extract_pages_content(pdf_path: str, start_page: int, end_page: int, fast_mode: bool = False):
    """
    Trích xuất toàn bộ nội dung văn bản (đọc chữ từ ảnh) của một đoạn trang PDF.
    fast_mode=True: Dùng JPEG 1.0x (nhanh hơn ~3x) cho tool real-time.
    fast_mode=False: Dùng PNG 1.5x (chất lượng cao hơn) cho quiz generation.
    """
    if not os.path.exists(pdf_path):
        return None

    doc = fitz.open(pdf_path)
    content_parts = [{"type": "text", "text": "Hãy đọc và trích xuất TOÀN BỘ nội dung chữ, công thức, khái niệm quan trọng có trong các trang sách này. Trả về dưới dạng một bài viết tóm tắt đầy đủ kiến thức định dạng Markdown, bám sát sách giáo khoa. KHÔNG bỏ sót công thức toán học/vật lý."}]

    # Validate pages
    max_idx = len(doc) - 1
    s_idx = max(start_page, 0)
    e_idx = min(end_page, max_idx)

    zoom = 1.0 if fast_mode else 1.5
    fmt  = "jpeg" if fast_mode else "png"
    mime = "image/jpeg" if fast_mode else "image/png"

    # Đọc từng trang trong khoảng
    for i in range(s_idx, e_idx + 1):
        page = doc.load_page(i)
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        img_data = pix.tobytes(fmt)
        img_b64 = base64.b64encode(img_data).decode("utf-8")
        
        content_parts.append({
            "type": "image_url",
            "image_url": {"url": f"data:{mime};base64,{img_b64}"}
        })

    llm = AgentFactory.get_llm()
    msg = HumanMessage(content=content_parts)
    print(f"🤖 Đang gửi trang {s_idx} đến {e_idx} cho Gemini đọc... [{'FAST/JPEG' if fast_mode else 'HQ/PNG'}]")
    result = await asyncio.to_thread(llm.invoke, [msg])
    
    return result.content

if __name__ == "__main__":

    import asyncio
    # Test file
    test_pdf = "/app/media/books/pdfs/Dia_10.pdf"
    loop = asyncio.get_event_loop()
    data = loop.run_until_complete(extract_toc_from_pdf(test_pdf))
    print(json.dumps(data, indent=2, ensure_ascii=False))
