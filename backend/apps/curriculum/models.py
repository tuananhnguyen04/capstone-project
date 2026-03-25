from django.db import models
from django.conf import settings
from apps.subjects.models import Subject

class Topic(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='topics')
    grade = models.SmallIntegerField() # TINYINT in SQL
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    sort_order = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'curriculum_topics'
        indexes = [
            models.Index(fields=['subject', 'grade'], name='idx_subject_grade'),
        ]

    def __str__(self):
        return f"{self.subject.code} - {self.title}"

class Lesson(models.Model):
    DIFFICULTY_CHOICES = (
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    )
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    lesson_text = models.TextField(blank=True, null=True) # LONGTEXT in SQL
    video_url = models.CharField(max_length=500, blank=True, null=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')
    difficulty_score = models.SmallIntegerField(default=5) # TINYINT in SQL
    sort_order = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'curriculum_lessons'
        indexes = [
            models.Index(fields=['topic'], name='idx_topic'),
        ]

    def __str__(self):
        return f"{self.topic.title} - {self.title}"

class LearningPath(models.Model):
    LEVEL_CHOICES = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='learning_paths')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='learning_paths')
    placement_attempt = models.ForeignKey('quiz.PlacementAttempt', on_delete=models.SET_NULL, null=True, blank=True, related_name='learning_paths')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, blank=True, null=True)
    ai_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'learning_paths'
        indexes = [
            models.Index(fields=['user', 'subject'], name='idx_user_subject_path'),
        ]

    def __str__(self):
        return f"Path for {self.user.username} - {self.subject.code}"

class LearningPathItem(models.Model):
    path = models.ForeignKey(LearningPath, on_delete=models.CASCADE, related_name='items')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='path_items')
    step_order = models.SmallIntegerField()

    class Meta:
        db_table = 'learning_path_items'
        indexes = [
            models.Index(fields=['path', 'step_order'], name='idx_path_order'),
        ]

    def __str__(self):
        return f"{self.path} - Step {self.step_order}"

class LearningProgress(models.Model):
    STATUS_CHOICES = (
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='learning_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    score = models.SmallIntegerField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'learning_progress'
        constraints = [
            models.UniqueConstraint(fields=['user', 'lesson'], name='uq_user_lesson'),
        ]
        indexes = [
            models.Index(fields=['user', 'status'], name='idx_user_status'),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title} - {self.status}"
