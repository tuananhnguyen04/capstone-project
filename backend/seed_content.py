import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject
from apps.curriculum.models import Chapter, Lesson
from apps.quiz.models import Quiz, Question, Answer

def seed_toan_hoc():
    print("🚀 Đang nạp dữ liệu mẫu cho môn Toán học...")
    
    # 1. Lấy hoặc tạo môn Toán
    subject, _ = Subject.objects.get_or_create(
        id=1, 
        defaults={'name': 'Toán học', 'description': 'Môn Toán lớp 12'}
    )
    
    # 2. Tạo Chapters
    chapters_data = [
        ("Hàm số bậc hai", "Kiến thức về đồ thị và bảng biến thiên hàm số bậc hai."),
        ("Đạo hàm", "Quy tắc tính đạo hàm và ứng dụng."),
        ("Nguyên hàm - Tích phân", "Tính toán nguyên hàm cơ bản."),
    ]
    
    for i, (title, desc) in enumerate(chapters_data):
        chapter, created = Chapter.objects.get_or_create(
            subject=subject,
            title=title,
            defaults={'description': desc, 'order_num': i}
        )
        if created:
            print(f"  - Đã tạo Chapter: {title}")
            
            # Tạo Bài học (Lesson) cho mỗi Chapter
            lessons_data = [
                (f"Lý thuyết {title}", f"Nội dung chi tiết về {title}. Đây là tài liệu quan trọng giúp bạn nắm vững kiến thức căn bản."),
                (f"Ví dụ minh họa {title}", f"Các bài tập ví dụ có lời giải chi tiết cho phần {title}.")
            ]
            for j, (l_title, l_content) in enumerate(lessons_data):
                Lesson.objects.get_or_create(
                    chapter=chapter,
                    title=l_title,
                    defaults={'content': l_content, 'order_num': j}
                )
            
            # Tạo Post-Quiz cho mỗi Chapter
            quiz, q_created = Quiz.objects.get_or_create(
                subject=subject,
                title=f"Kiểm tra: {title}",
                quiz_type='POST_TEST',
                defaults={
                    'description': f'Bài kiểm tra tổng hợp chương {title}',
                    'chapter_coverage': [title],
                    'passing_score': 70
                }
            )
            if q_created:
                # Thêm 1 câu hỏi mẫu
                q = Question.objects.create(
                    quiz=quiz,
                    question_text=f"Câu hỏi mẫu về {title}?",
                    question_type='MCQ',
                    order_num=1
                )
                Answer.objects.create(question=q, answer_text="Đáp án đúng (A)", is_correct=True, order_num=0)
                Answer.objects.create(question=q, answer_text="Đáp án sai (B)", is_correct=False, order_num=1)

    print("✅ Hoàn tất nạp dữ liệu mẫu!")

if __name__ == "__main__":
    seed_toan_hoc()
