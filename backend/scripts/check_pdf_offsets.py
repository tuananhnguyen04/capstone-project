import fitz
import os
from pathlib import Path

def find_pdf_offsets():
    media_path = Path("d:/Capstone2---C2SE.07/backend/media/books/pdfs")
    pdf_files = list(media_path.glob("*.pdf"))
    
    print(f"{'File Name':<25} | {'Physical Page 1 is at PDF Index':<30}")
    print("-" * 60)
    
    for pdf_path in pdf_files:
        try:
            doc = fitz.open(pdf_path)
            offset = 0
            # Quét 10 trang đầu để tìm dấu hiệu trang 1
            for i in range(min(15, len(doc))):
                page = doc.load_page(i)
                text = page.get_text().lower()
                
                # Tìm các dấu hiệu của trang 1 hoặc Chương 1 hoặc Bài 1
                if "trang 1" in text or "bài 1" in text or "chương 1" in text or "chương i" in text:
                    # Nếu tìm thấy, giả định đây là bắt đầu nội dung
                    # Thông thường trang 1 in trên sách sẽ là index này
                    # Nhưng để chính xác hơn, ta tìm số "1" cô lập ở góc trang
                    offset = i
                    break
            
            print(f"{pdf_path.name:<25} | {offset:<30}")
            doc.close()
        except Exception as e:
            print(f"{pdf_path.name:<25} | Error: {e}")

if __name__ == "__main__":
    find_pdf_offsets()
