from django.db import models
from django.conf import settings
from apps.subjects.models import Subject

class DailyQuest(models.Model):
    title = models.CharField(max_length=255)
    question_text = models.TextField()
    # options format: {"A": "...", "B": "...", "C": "...", "D": "..."}
    options = models.JSONField()
    correct_answer = models.CharField(max_length=1) # A, B, C, or D
    explanation = models.TextField(blank=True, null=True)
    grade_level = models.IntegerField()
    date = models.DateField(auto_now_add=True)
    
    # Leveling & Progression (Ascension Tower)
    floor_level = models.IntegerField(default=1) # 1 to 10
    
    # Optional: link to a specific subject if generated for one
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Daily Quest {self.date} - Grade {self.grade_level}"

class Badge(models.Model):
    CATEGORIES = [
        ('LEARNING', 'Học tập'),
        ('ARENA', 'Đấu trường'),
        ('SOCIAL', 'Xã hội'),
        ('CONSISTENCY', 'Chuyên cần'),
        ('AI', 'Trí tuệ nhân tạo'),
    ]
    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True, default='GENERIC_BADGE')
    description = models.TextField()
    icon_url = models.CharField(max_length=255, blank=True, null=True) 
    category = models.CharField(max_length=20, choices=CATEGORIES, default='LEARNING')
    
    # Logic điều kiện
    criteria_type = models.CharField(max_length=50, default='generic', help_text="Ví dụ: lessons_completed, pvp_wins, chat_count")
    requirement_value = models.IntegerField(default=0)

    def __str__(self):
        return f"[{self.category}] {self.name}"

class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'badge')

    def __str__(self):
        return f"{self.user.username} - {self.badge.name}"

class UserStat(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='stats')
    
    # Học tập
    lessons_completed = models.IntegerField(default=0)
    perfect_quizzes = models.IntegerField(default=0)
    total_xp = models.IntegerField(default=0)
    
    # Đấu trường
    pvp_wins = models.IntegerField(default=0)
    pvp_games_played = models.IntegerField(default=0)
    max_win_streak = models.IntegerField(default=0)
    tower_floor_reached = models.IntegerField(default=0)
    
    # Xã hội & AI
    chat_messages_count = models.IntegerField(default=0)
    ai_explanations_requested = models.IntegerField(default=0)
    gems_earned = models.IntegerField(default=0)
    
    # Chuyên cần
    login_streak = models.IntegerField(default=0)
    last_login_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Stats for {self.user.username}"

class StoreItem(models.Model):
    ITEM_TYPES = [
        ('STREAK_FREEZE', 'Băng nén chuỗi'),
        ('XP_BOOST', 'Tăng tốc XP'),
        ('THEME', 'Giao diện đặc biệt'),
        ('HINT', 'Gợi ý bài tập'),
        ('OTHER', 'Khác'),
    ]
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    price_gems = models.IntegerField(default=50)
    item_type = models.CharField(max_length=20, choices=ITEM_TYPES, default='OTHER')
    icon_name = models.CharField(max_length=50, default='fas fa-cube') # FontAwesome icon name
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class UserInventory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='inventory')
    item = models.ForeignKey(StoreItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    acquired_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False) # For one-time use items like Streak Freeze

    class Meta:
        verbose_name_plural = "User Inventories"

    def __str__(self):
        return f"{self.user.username} - {self.item.name} ({self.quantity})"
