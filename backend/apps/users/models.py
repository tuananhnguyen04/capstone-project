from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='USER')
    
    # Gamification fields
    points = models.IntegerField(default=0)
    streak = models.IntegerField(default=0)
    rank = models.CharField(max_length=50, default='Tập Sự')
    grade_level = models.IntegerField(default=12)
    last_quest_date = models.DateField(null=True, blank=True)
    completed_quests = models.JSONField(default=list, blank=True) # Danh sách ID quest đã hoàn thành hôm nay

    # AI & Chat Preferences
    ai_preferences = models.TextField(blank=True, default="")
    is_global_history_enabled = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # --- Các field thông tin user ---
    student_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    birth_year = models.SmallIntegerField(null=True, blank=True)
    grade = models.SmallIntegerField(null=True, blank=True) # TINYINT in SQL
    
    # --- Field ảnh đại diện ---
    #  để lưu link ảnh khi user đăng nhập bằng Google
    avatar_url = models.CharField(max_length=500, null=True, blank=True)
    #  Dành cho trường hợp user muốn upload trực tiếp file ảnh từ máy
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    # --- Trạng thái và Thời gian ---
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['role', 'grade'], name='idx_role_grade'),
        ]

    def __str__(self):
        return f"{self.username} - {self.role}"