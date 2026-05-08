import os
import base64
import json
import asyncio
from pathlib import Path

# Add path for ai_service imports
import sys
sys.path.append(str(Path(__file__).parent))

import fitz  # PyMuPDF
from langchain_core.messages import HumanMessage
from agent import AgentFactory
import requests

BACKEND_URL = "http://edututor_backend:8000"

async def extract_toc_from_pdf(pdf_path: str):
    """
    Uses Gemini Multimodal to read PDF pages as images 
    and extract Chapter/Lesson structure.
    """
    print(f"--- Processing PDF: {pdf_path} ---")
    if not os.path.exists(pdf_path):
        print("[Error] File does not exist!")
        return None

    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f"[Error] Failed to open PDF: {e}")
        return None

    num_pages_to_check = min(15, len(doc))
    content_parts = [{
        "type": "text", 
        "text": (
            "BẠN LÀ CHUYÊN GIA PHÂN TÍCH CHƯƠNG TRÌNH HỌC (CURRICULUM SPECIALIST).\n"
            "Hãy phân tích các hình ảnh mục lục từ sách giáo khoa này và trích xuất cấu trúc chương trình học chính xác.\n\n"
            "QUY TẮC TRÍCH XUẤT:\n"
            "1. Chỉ lấy các 'Chương' (hoặc 'Phần' lớn) và các 'Bài học' (hoặc 'Chủ đề' cụ thể) mang nội dung kiến thức cốt lõi.\n"
            "2. BỎ QUA HOÀN TOÀN các mục không phải kiến thức: Lời nói đầu, Hướng dẫn sử dụng sách, Mục lục, Phụ lục, Bảng tra cứu, Thuật ngữ, Tài liệu tham khảo.\n"
            "3. Cấu trúc phân cấp: Mỗi 'chapter' phải chứa một danh sách các 'lessons' tương ứng bên trong nó.\n"
            "4. Trích xuất chính xác 'page_start' (số trang in trên sách) của từng bài học.\n"
            "5. QUAN TRỌNG: Hãy xác định 'PDF_OFFSET'. Hãy tìm trang in số '1' (trang nội dung đầu tiên). Nếu trang in số '1' đó nằm ở hình ảnh thứ 5 tôi gửi, thì OFFSET là 4 (vì index bắt đầu từ 0).\n\n"
            "YÊU CẦU TRẢ VỀ ĐỊNH DẠNG JSON (KHÔNG GIẢI THÍCH):\n"
            "{\n"
            "  \"pdf_offset\": 4,\n"
            "  \"chapters\": [\n"
            "    {\n"
            "      \"chapter_title\": \"Tên chương\",\n"
            "      \"lessons\": [\n"
            "        {\"lesson_title\": \"Tên bài\", \"page_start\": 12}\n"
            "      ]\n"
            "    }\n"
            "  ]\n"
            "}"
        )
    }]

    for i in range(num_pages_to_check):
        page = doc.load_page(i)
        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
        img_data = pix.tobytes("png")
        img_b64 = base64.b64encode(img_data).decode("utf-8")
        
        content_parts.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{img_b64}"}
        })
    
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
    
    print("--- Sending images to Gemini for TOC scanning ---")
    result = await asyncio.to_thread(llm.invoke, [msg])
    
    raw_text = result.content
    try:
        import re
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', raw_text)
        json_str = json_match.group(1) if json_match else raw_text
        start_curly = json_str.find('{')
        start_bracket = json_str.find('[')
        
        # Tìm vị trí bắt đầu thực sự (là { hoặc [)
        if start_curly != -1 and (start_bracket == -1 or start_curly < start_bracket):
            start = start_curly
            end = json_str.rfind('}')
        else:
            start = start_bracket
            end = json_str.rfind(']')

        if start != -1 and end != -1:
            data = json.loads(json_str[start:end+1])
            return data
        else:
            print("[Error] No valid JSON found in response.")
            return None
    except Exception as e:
        print(f"[Error] Failed to parse JSON: {e}")
        return None

async def extract_pages_content(pdf_path: str, start_page: int, end_page: int, fast_mode: bool = False):
    """
    Extracts text content from PDF pages using vision.
    """
    if not os.path.exists(pdf_path):
        return None

    doc = fitz.open(pdf_path)
    content_parts = [{"type": "text", "text": "Extract ALL text, formulas, and concepts from these pages into a detailed Markdown summary."}]

    max_idx = len(doc) - 1
    s_idx = max(start_page, 0)
    e_idx = min(end_page, max_idx)

    zoom = 1.0 if fast_mode else 1.5
    fmt  = "jpeg" if fast_mode else "png"
    mime = "image/jpeg" if fast_mode else "image/png"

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
    print(f"--- Sending pages {s_idx} to {e_idx} to Gemini... [Mode: {'FAST' if fast_mode else 'HQ'}] ---")
    result = await asyncio.to_thread(llm.invoke, [msg])
    
    return result.content

if __name__ == "__main__":
    import asyncio
    test_pdf = "/app/media/books/pdfs/Dia_10.pdf"
    loop = asyncio.get_event_loop()
    data = loop.run_until_complete(extract_toc_from_pdf(test_pdf))
    print(json.dumps(data, indent=2, ensure_ascii=False))
