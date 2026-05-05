import os, django, requests, random, sys
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from apps.subjects.models import Subject
from apps.curriculum.models import Chapter, Topic
from apps.quiz.models import Quiz, Question, Answer

def pro_rag_seeder():
    print("🚀 ĐANG KHỞI CHẠY ENGINE PRO-RAG: ĐỌC SÁCH GIÁO KHOA THẬT...")
    
    subjects = Subject.objects.all()
    pdf_map = {"Toán học": "Toan", "Vật lý": "Ly", "Hóa học": "Hoa", "Lịch sử": "Su", "Địa lý": "Dia", "GDCD": "GDCD"}

    for subj in subjects:
        prefix = pdf_map.get(subj.name)
        if not prefix: continue
        
        chapters = list(Chapter.objects.filter(subject=subj))
        quiz = Quiz.objects.filter(subject=subj, quiz_type='PRACTICE').first()
        if not quiz:
            quiz = Quiz.objects.create(
                subject=subj, 
                quiz_type='PRACTICE', 
                title=f'Luyện tập {subj.name}'
            )
        
        for chapter in chapters:
            print(f"📖 Đang đọc sách cho Chương: {chapter.title} ({subj.name} {subj.grade_level})")
            
            # 1. Trích xuất văn bản thực tế từ sách (Lấy khoảng 5-10 trang)
            pdf_file = f"/app/media/books/pdfs/{prefix}_{subj.grade_level}.pdf"
            if prefix == "Toan": pdf_file = f"/app/media/books/pdfs/Toan_{subj.grade_level}_T1.pdf"
            
            text_context = ""
            try:
                # Đọc khoảng trang 50-60 (đây là nơi thường bắt đầu kiến thức chính)
                # Lý tưởng nhất là chúng ta sẽ map từng trang vào từng chương, nhưng hiện tại lấy 10 trang mẫu để AI có context thật
                r_ext = requests.post("http://ai_service:8001/api/v1/extract-pages", 
                                     json={"pdf_path": pdf_file, "start_page": 40, "end_page": 55}, 
                                     headers={'X-AI-Service-Key': 'dev-ai-key-edututor-2024'}, timeout=40)
                text_context = r_ext.json().get('content', '')
            except: pass

            # 2. Xóa câu cũ
            Question.objects.filter(topic__lesson__chapter=chapter).delete()
            
            topics = list(Topic.objects.filter(lesson__chapter=chapter))
            for topic in topics:
                print(f"   ✍️ Đang soạn đề cho bài: {topic.title}")
                try:
                    r = requests.post("http://ai_service:8001/api/v1/generate-quiz", 
                                     json={
                                         "subject_name": subj.name, 
                                         "grade_level": subj.grade_level,
                                         "chapter_title": chapter.title,
                                         "num_questions": 5, # Mỗi bài lấy 5 câu
                                         "context": text_context[:4000] # Gửi 4000 ký tự đầu của sách cho AI
                                     }, 
                                     headers={'X-AI-Service-Key': 'dev-ai-key-edututor-2024'}, timeout=60)
                    if r.status_code == 200:
                        qs = r.json()['questions']
                        for q_ai in qs:
                            q = Question.objects.create(quiz=quiz, topic=topic, question_text=q_ai['question'], explanation=q_ai.get('explanation', ''))
                            for idx, opt in enumerate(q_ai['options']):
                                Answer.objects.create(question=q, answer_text=opt, is_correct=(idx == q_ai['correct_index']), order_num=idx)
                except Exception as e:
                    print(f"   ❌ Lỗi: {e}")

if __name__ == "__main__":
    pro_rag_seeder()
