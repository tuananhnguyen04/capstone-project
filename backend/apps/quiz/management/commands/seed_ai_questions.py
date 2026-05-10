import os
import requests
import json
from django.core.management.base import BaseCommand
from apps.subjects.models import Subject
from apps.curriculum.models import Topic, Chapter
from apps.quiz.models import Quiz, Question, Answer
from django.conf import settings

class Command(BaseCommand):
    help = 'Tự động sinh câu hỏi AI cho các Topic/Chương còn thiếu'

    def add_arguments(self, parser):
        parser.add_argument('--subject_id', type=int, help='ID môn học cụ thể')
        parser.add_argument('--limit', type=int, default=300, help='Số lượng topic tối đa (mặc định 300 để phủ toàn bộ 271 bài)')

    def handle(self, *args, **options):
        # Fix Unicode for Windows
        import sys
        if sys.stdout.encoding != 'utf-8':
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

        subject_id = options.get('subject_id')
        limit = options.get('limit')

        # Tìm các Topic chưa có câu hỏi - ƯU TIÊN CÁC BÀI ĐANG TRỐNG
        query = Topic.objects.filter(questions__isnull=True)
        if subject_id:
            query = query.filter(lesson__chapter__subject_id=subject_id)
        
        # Sắp xếp để nạp theo thứ tự môn/chương/bài
        topics = query.order_by('lesson__chapter__subject__grade_level', 'lesson__chapter__subject__name', 'lesson__chapter__order_num', 'lesson__order_num')[:limit]

        if not topics.count():
            self.stdout.write("Tat ca cac Topic deu da co cau hoi!")
            return

        self.stdout.write(f"Bat dau chien dich nap du lieu cho {topics.count()} bai hoc con thieu...")
        ai_base_url = getattr(settings, 'AI_SERVICE_BASE_URL', 'http://ai_service:8001').rstrip('/')
        ai_url = f"{ai_base_url}/api/v1/generate-quiz"
        headers = {"X-AI-Service-Key": settings.AI_SERVICE_KEY}

        for topic in topics:
            subject = topic.lesson.chapter.subject
            chapter = topic.lesson.chapter
            
            self.stdout.write(f"Dang sinh cau hoi cho Topic ID: {topic.id}")

            # Yêu cầu AI sinh theo cấu trúc: 3 Nhận biết/Thông hiểu, 1 Vận dụng, 1 Phân tích/Đánh giá
            payload = {
                "subject_name": subject.name,
                "grade_level": subject.grade_level,
                "chapter_title": chapter.title,
                "num_questions": 5,
                "lesson_id": topic.lesson.id,
                "context": (
                    "YÊU CẦU PHÂN TẦNG BLOOM CHI TIẾT:\n"
                    "- 2 câu Mức 1 (Nhận biết)\n"
                    "- 1 câu Mức 2 (Thông hiểu)\n"
                    "- 1 câu Mức 3 (Vận dụng)\n"
                    "- 1 câu Mức 4 hoặc 5 (Vận dụng cao/Phân tích)\n"
                    "Đảm bảo mỗi câu có trường 'bloom_level' và 'difficulty_score' tương ứng chính xác."
                )
            }

            try:
                resp = requests.post(ai_url, json=payload, headers=headers, timeout=150)
                if resp.status_code == 200:
                    data = resp.json()
                    questions_data = data.get('questions', [])
                    
                    # Tìm hoặc tạo Quiz PRACTICE cho Subject
                    quiz, _ = Quiz.objects.get_or_create(
                        subject=subject,
                        quiz_type='PRACTICE',
                        defaults={
                            'title': f'Luyện tập: {subject.name}',
                            'description': 'Hệ thống câu hỏi luyện tập phân tầng theo Bloom Taxonomy.'
                        }
                    )

                    for q_data in questions_data:
                        q = Question.objects.create(
                            quiz=quiz,
                            topic=topic,
                            question_text=q_data['question'],
                            question_type='MCQ',
                            chapter_title=chapter.title,
                            explanation=q_data.get('explanation', ''),
                            bloom_level=int(q_data.get('bloom_level', 1)),
                            difficulty_level=int(q_data.get('bloom_level', 1)),
                            difficulty_score=float(q_data.get('difficulty_score', 1.0))
                        )
                        for idx, opt in enumerate(q_data['options']):
                            Answer.objects.create(
                                question=q,
                                answer_text=opt,
                                is_correct=(idx == q_data['correct_index']),
                                order_num=idx
                            )
                    self.stdout.write(self.style.SUCCESS(f"Da nap 5 cau hoi cho Topic ID: {topic.id}"))
                else:
                    self.stdout.write(self.style.ERROR(f"Loi AI Service: {resp.text}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Loi ket noi: {str(e)}"))

