from django.db import models
from django.conf import settings
from apps.subjects.models import Subject, SubjectDocument


class Quiz(models.Model):
    QUIZ_TYPES = [
        ('PRE_TEST', 'Pre-Test (Đầu vào)'),
        ('POST_TEST', 'Post-Test (Vượt ải)'),
        ('PRACTICE', 'Practice (Luyện tập AI)'),
        ('CHAPTER_TEST', 'Chapter Test (Đánh giá đầu vào theo Chương)'),
    ]
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='quizzes')
    related_document = models.ForeignKey(
        SubjectDocument, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='quizzes',
        help_text="Tài liệu/trang sách liên kết (Dành cho Post-test và Practice)"
    )
    quiz_type = models.CharField(max_length=20, choices=QUIZ_TYPES, default='PRACTICE')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    difficulty = models.CharField(max_length=20, blank=True, null=True)
    passing_score = models.IntegerField(default=70, help_text="Điểm sàn để vượt qua (%)")
    # Lưu chapter_title để evaluator biết câu thuộc chương nào
    chapter_coverage = models.JSONField(
        default=list, blank=True,
        help_text="Danh sách chapter_title mà quiz này bao phủ"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.quiz_type}] {self.title}"


class Question(models.Model):
    QUESTION_TYPES = [
        ('MCQ', 'Trắc nghiệm 1 đáp án'),
        ('TRUE_FALSE', 'Đúng/Sai'),
    ]
    LEVEL_CHOICES = [
        (1, 'Nhận biết (Dễ)'),
        (2, 'Thông hiểu (Trung bình)'),
        (3, 'Vận dụng (Khá)'),
        (4, 'Vận dụng cao (Khó)'),
        (5, 'Cực khó (Nâng cao)'),
    ]
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    
    # Liên kết phân cấp: trỏ trực tiếp đến Topic (Phần nhỏ của bài học)
    topic = models.ForeignKey(
        'curriculum.Topic', 
        on_delete=models.SET_NULL, 
        null=True, blank=True,
        related_name='questions',
        help_text="Liên kết câu hỏi với mục kiến thức cụ thể"
    )
    
    difficulty_level = models.IntegerField(
        choices=LEVEL_CHOICES, 
        default=1,
        help_text="Mức độ từ 1 (Dễ) đến 5 (Khó)"
    )

    question_text = models.TextField()
    question_type = models.CharField(max_length=50, default='MCQ', choices=QUESTION_TYPES)
    
    # Giữ lại chapter_title làm dự phòng cho dữ liệu cũ (optional)
    chapter_title = models.CharField(max_length=255, blank=True, null=True)
    
    explanation = models.TextField(blank=True, null=True, help_text="Giải thích đáp án đúng")
    order_num = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        prefix = f"[{self.get_difficulty_level_display()}]"
        return f"{prefix} Q{self.order_num}: {self.question_text[:60]}"


class Answer(models.Model):
    """Đáp án cho mỗi câu hỏi (A, B, C, D)."""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    answer_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    order_num = models.IntegerField(default=0)

    class Meta:
        ordering = ['order_num']

    def __str__(self):
        correct_tag = " ✓" if self.is_correct else ""
        return f"Q{self.question_id} - {self.answer_text[:40]}{correct_tag}"


class QuizSubmission(models.Model):
    """Kết quả nộp bài của người dùng."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_submissions'
    )
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='submissions')
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    # {"question_id": answer_id, ...} — lưu câu trả lời của user
    answers_data = models.JSONField(default=dict, blank=True)
    # Danh sách chapter_title mà user trả lời sai (để evaluator dùng)
    wrong_chapters = models.JSONField(default=list, blank=True)
    passed = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} - {self.score}%"
