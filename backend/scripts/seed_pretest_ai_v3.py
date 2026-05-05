import os
import django
import sys
import requests
import time
import random

# Thiết lập Django
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject
from apps.curriculum.models import Chapter
from apps.quiz.models import Quiz, Question, Answer

AI_GEN_URL = "http://ai_service:8001/api/v1/generate-quiz"
AI_EXTRACT_URL = "http://ai_service:8001/api/v1/extract-pages"
HEADERS = {'X-AI-Service-Key': 'dev-ai-key-edututor-2024'}

def seed_pretest_ultimate():
    print("🔥 KHỞI CHẠY ENGINE PRE-TEST ULTIMATE: ĐỌC FULL SÁCH ĐỂ ĐÁNH GIÁ NĂNG LỰC...")
    
    subjects = Subject.objects.all()
    pdf_map = {"Toán học": "Toan", "Vật lý": "Ly", "Hóa học": "Hoa", "Lịch sử": "Su", "Địa lý": "Dia", "GDCD": "GDCD"}

    for subj in subjects:
        prefix = pdf_map.get(subj.name)
        if not prefix: continue
        
        print(f"\n--- 🎯 Soạn đề Pre-test Master cho: {subj.name} Lớp {subj.grade_level} ---")
        
        quiz, _ = Quiz.objects.get_or_create(
            subject=subj, quiz_type='PRE_TEST',
            defaults={'title': f"Đánh giá năng lực: {subj.name}", 'difficulty': 'MIXED'}
        )
        # Xóa đề cũ
        quiz.questions.all().delete()
        
        chapters = list(Chapter.objects.filter(subject=subj))
        if not chapters: continue
        
        # Chúng ta sẽ lấy 40 câu hỏi, chia đều cho các chương
        qs_per_chapter = max(2, 40 // len(chapters))
        total_q = 0
        
        # Xác định file PDF
        pdf_file = f"/app/media/books/pdfs/{prefix}_{subj.grade_level}.pdf"
        if prefix == "Toan": pdf_file = f"/app/media/books/pdfs/Toan_{subj.grade_level}_T1.pdf"

        for idx, chapter in enumerate(chapters):
            print(f"   📖 Đang đọc Chương {idx+1}: {chapter.title}...")
            
            # Giả lập lật sách: Mỗi chương cách nhau khoảng 20 trang
            start_p = 5 + (idx * 20) 
            
            try:
                # 1. Trích xuất text từ sách
                r_ext = requests.post(AI_EXTRACT_URL, 
                                     json={"pdf_path": pdf_file, "start_page": start_p, "end_page": start_p + 10}, 
                                     headers=HEADERS, timeout=30)
                context = r_ext.json().get('content', '')
                
                # 2. Gọi AI soạn câu hỏi từ context đó
                r_gen = requests.post(AI_GEN_URL, 
                                     json={
                                         "subject_name": subj.name,
                                         "grade_level": subj.grade_level,
                                         "chapter_title": chapter.title,
                                         "num_questions": qs_per_chapter,
                                         "context": context
                                     }, 
                                     headers=HEADERS, timeout=60)
                
                if r_gen.status_code == 200:
                    qs_ai = r_gen.json().get('questions', [])
                    for q_data in qs_ai:
                        q = Question.objects.create(
                            quiz=quiz,
                            question_text=q_data['question'],
                            explanation=q_data.get('explanation', ''),
                            difficulty_level=random.randint(1, 5),
                            chapter_title=chapter.title
                        )
                        for o_idx, opt_text in enumerate(q_data['options']):
                            Answer.objects.create(
                                question=q,
                                answer_text=opt_text,
                                is_correct=(o_idx == q_data['correct_index']),
                                order_num=o_idx
                            )
                        total_q += 1
                    print(f"      ✅ Đã nạp {len(qs_ai)} câu hỏi chuẩn RAG.")
            except Exception as e:
                print(f"      ❌ Lỗi chương {chapter.title}: {e}")

        print(f"✅ HOÀN TẤT PRE-TEST CHO {subj.name}: {total_q} CÂU HỎI CHUẨN SÁCH GIÁO KHOA.")

if __name__ == "__main__":
    seed_pretest_ultimate()
