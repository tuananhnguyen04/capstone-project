import os, django, requests, random, sys

# ── Cấu hình URL & Key ──────────────────────────────────────────
AI_SERVICE_URL = "http://localhost:8001"
AI_HEADERS = {"X-AI-Service-Key": "dev-ai-key-edututor-2024"}
DJANGO_BACKEND_URL = "http://localhost:8000"
# ────────────────────────────────────────────────────────────────

sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject
from apps.curriculum.models import Chapter, Lesson, Topic
from apps.quiz.models import Quiz, Question, Answer

def pro_rag_seeder_v3():
    print("🚀 ENGINE PRO-RAG V3: CHẨN ĐOÁN & DẠY HỌC CHUYÊN SÂU")
    
    subjects = Subject.objects.all()
    # Chỉnh lại PDF Path cho môi trường local (Windows/Linux)
    pdf_map = {"Toán học": "Toan", "Vật lý": "Ly", "Hóa học": "Hoa", "Lịch sử": "Su", "Địa lý": "Dia", "GDCD": "GDCD"}

    for subj in subjects:
        prefix = pdf_map.get(subj.name)
        if not prefix: continue
        
        quiz = Quiz.objects.get_or_create(subject=subj, quiz_type='PRACTICE', defaults={'title': f'Luyện tập {subj.name}'})[0]
        chapters = Chapter.objects.filter(subject=subj)
        
        for chapter in chapters:
            print(f"📖 Đang phân tích Chương: {chapter.title}")
            
            # 1. Trích xuất văn bản thực tế
            # Note: Sửa đường dẫn để phù hợp với máy local của bạn
            pdf_file = f"backend/media/books/pdfs/{prefix}_{subj.grade_level}.pdf"
            if prefix == "Toan": pdf_file = f"backend/media/books/pdfs/Toan_{subj.grade_level}_T1.pdf"
            
            text_context = ""
            try:
                r_ext = requests.post(f"{AI_SERVICE_URL}/api/v1/extract-pages", 
                                     json={"pdf_path": pdf_file, "start_page": 20, "end_page": 35}, 
                                     headers=AI_HEADERS, timeout=40)
                text_context = r_ext.json().get('content', '')
            except: pass

            print(f"   🧠 AI đang trích xuất các bài học nhỏ (Topics) từ sách...")
            try:
                lesson = Lesson.objects.get_or_create(chapter=chapter, title=f"Kiến thức {chapter.title}")[0]
                
                r_topics = requests.post(f"{AI_SERVICE_URL}/api/v1/chat", 
                                        json={
                                            "message": f"Dựa trên nội dung sau, hãy liệt kê các chủ đề (Topics) chính của chương '{chapter.title}'. Trả về danh sách tên, mỗi tên trên 1 dòng. Content: {text_context[:2000]}",
                                            "mode": "expert"
                                        }, headers=AI_HEADERS, timeout=30)
                
                topic_names = r_topics.json().get('response', '').split('\n')
                topic_names = [t.strip('- ').strip() for t in topic_names if len(t.strip()) > 5][:5]
                
                for t_name in topic_names:
                    topic = Topic.objects.get_or_create(lesson=lesson, title=t_name)[0]
                    print(f"     📍 Đã xác định Chủ đề: {t_name}")
                    
                    Question.objects.filter(topic=topic).delete()
                    
                    r_quiz = requests.post(f"{AI_SERVICE_URL}/api/v1/generate-quiz", 
                                          json={
                                              "subject_name": subj.name, 
                                              "grade_level": subj.grade_level,
                                              "chapter_title": t_name,
                                              "num_questions": 6, 
                                              "context": text_context[:4000]
                                          }, headers=AI_HEADERS, timeout=60)
                    
                    if r_quiz.status_code == 200:
                        qs = r_quiz.json()['questions']
                        for q_ai in qs:
                            q = Question.objects.create(quiz=quiz, topic=topic, question_text=q_ai['question'], explanation=q_ai.get('explanation', ''))
                            for idx, opt in enumerate(q_ai['options']):
                                Answer.objects.create(question=q, answer_text=opt, is_correct=(idx == q_ai['correct_index']), order_num=idx)
            except Exception as e:
                print(f"   ❌ Lỗi tại chương {chapter.title}: {e}")

if __name__ == "__main__":
    pro_rag_seeder_v3()
