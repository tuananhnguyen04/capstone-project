from django.db import models
from django.conf import settings
from apps.subjects.models import Subject, SubjectDocument

# ----------------------------------------------------
# PLACEMENT TESTS
# ----------------------------------------------------
class PlacementTest(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='placement_tests')
    title = models.CharField(max_length=255, blank=True, null=True)
    total_questions = models.SmallIntegerField(default=5) # TINYINT in SQL
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'placement_tests'

    def __str__(self):
        return f"{self.subject.code} - {self.title}"

class PlacementQuestion(models.Model):
    TYPE_CHOICES = (
        ('mcq', 'Multiple Choice'),
        ('essay', 'Essay'),
    )
    OPTION_CHOICES = (
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'),
    )
    test = models.ForeignKey(PlacementTest, on_delete=models.CASCADE, related_name='questions')
    question_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    question_text = models.TextField()
    option_a = models.TextField(blank=True, null=True)
    option_b = models.TextField(blank=True, null=True)
    option_c = models.TextField(blank=True, null=True)
    option_d = models.TextField(blank=True, null=True)
    correct_option = models.CharField(max_length=1, choices=OPTION_CHOICES, blank=True, null=True)
    max_score = models.SmallIntegerField(default=10) # TINYINT in SQL
    sort_order = models.SmallIntegerField(default=0)

    class Meta:
        db_table = 'placement_questions'

    def __str__(self):
        return f"{self.test} - {self.question_text[:30]}"

class PlacementAttempt(models.Model):
    LEVEL_CHOICES = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='placement_attempts')
    test = models.ForeignKey(PlacementTest, on_delete=models.CASCADE, related_name='attempts')
    total_score = models.FloatField(null=True, blank=True)
    ai_level = models.CharField(max_length=20, choices=LEVEL_CHOICES, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'placement_attempts'
        indexes = [
            models.Index(fields=['user', 'test'], name='idx_pa_user_test'),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.test.title}"

class PlacementAnswer(models.Model):
    OPTION_CHOICES = (
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'),
    )
    attempt = models.ForeignKey(PlacementAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(PlacementQuestion, on_delete=models.CASCADE, related_name='answers')
    chosen_option = models.CharField(max_length=1, choices=OPTION_CHOICES, blank=True, null=True)
    essay_text = models.TextField(blank=True, null=True)
    image_url = models.CharField(max_length=500, blank=True, null=True)
    ai_score = models.FloatField(blank=True, null=True)
    ai_feedback = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'placement_answers'
        indexes = [
            models.Index(fields=['attempt'], name='idx_pa_attempt'),
        ]

    def __str__(self):
        return f"Ans: {self.attempt} - {self.question.id}"

# ----------------------------------------------------
# QUIZZES
# ----------------------------------------------------
class Quiz(models.Model):
    QUIZ_TYPES = [
        ('PRE_TEST', 'Pre-Test (Đầu vào)'),
        ('POST_TEST', 'Post-Test (Vượt ải)'),
        ('PRACTICE', 'Practice (Luyện tập AI)'),
    ]
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='quizzes')
    related_document = models.ForeignKey(SubjectDocument, on_delete=models.SET_NULL, null=True, blank=True, related_name='quizzes', help_text="Tài liệu/trang sách liên kết (Dành cho Post-test và Practice)")
    quiz_type = models.CharField(max_length=20, choices=QUIZ_TYPES, default='PRACTICE')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    difficulty = models.CharField(max_length=20, blank=True, null=True)
    passing_score = models.IntegerField(default=70, help_text="Điểm sàn để vượt qua (%)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'quizzes'
        indexes = [
            models.Index(fields=['subject', 'grade'], name='idx_quiz_subject_grade'),
        ]

    def __str__(self):
        return self.title

class QuizQuestion(models.Model):
    OPTION_CHOICES = (
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'),
    )
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.TextField()
    option_b = models.TextField()
    option_c = models.TextField()
    option_d = models.TextField()
    correct_option = models.CharField(max_length=1, choices=OPTION_CHOICES, blank=True, null=True)
    explanation = models.TextField(blank=True, null=True)
    sort_order = models.SmallIntegerField(default=0)

    class Meta:
        db_table = 'quiz_questions'

    def __str__(self):
        return f"{self.quiz.title} - Q{self.sort_order}"

class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.SmallIntegerField(null=True, blank=True)
    total_questions = models.SmallIntegerField(null=True, blank=True)
    correct_count = models.SmallIntegerField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'quiz_attempts'
        indexes = [
            models.Index(fields=['user', 'quiz'], name='idx_user_quiz'),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}"

class QuizAttemptAnswer(models.Model):
    OPTION_CHOICES = (
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'),
    )
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='answers')
    chosen_option = models.CharField(max_length=1, choices=OPTION_CHOICES, blank=True, null=True)
    is_correct = models.BooleanField(null=True, blank=True)

    class Meta:
        db_table = 'quiz_attempt_answers'
        indexes = [
            models.Index(fields=['attempt'], name='idx_qaa_attempt'),
        ]

    def __str__(self):
        return f"QAns: {self.attempt} - {self.question.id}"
