from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('USER', 'User'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='USER')
    full_name = models.CharField(max_length=255, blank=True)
    avatar_url = models.CharField(max_length=500, blank=True)
    
    # Gamification fields (Gamification 2.0)
    gems = models.IntegerField(default=0)
    total_xp = models.IntegerField(default=0) # Lifetime progress
    current_streak = models.IntegerField(default=0)
    max_streak = models.IntegerField(default=0)
    
    # Legacy/Status fields
    rank = models.CharField(max_length=50, default='Tập Sự')
    grade_level = models.IntegerField(default=12)
    last_quest_date = models.DateField(null=True, blank=True)
    completed_quests = models.JSONField(default=list, blank=True) # Danh sách ID quest đã hoàn thành hôm nay

    # AI & Chat Preferences
    ai_preferences = models.TextField(blank=True, default="")
    is_global_history_enabled = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    def update_rank(self, commit=True):
        """Calculates and updates the rank string based on total_xp."""
        if self.total_xp >= 10000: self.rank = "Huyền Thoại"
        elif self.total_xp >= 5000: self.rank = "Đại Hiệp"
        elif self.total_xp >= 2000: self.rank = "Chiến Binh"
        elif self.total_xp >= 500: self.rank = "Học Giả"
        else: self.rank = "Tập Sự"
        
        if commit:
            self.save(update_fields=['rank'])

    def __str__(self):
        return f"{self.username} - {self.role}"

class LearningPath(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='learning_path')
    # Using 'apps.curriculum.Chapter' to avoid circular import if necessary, 
    # though users doesn't import from curriculum yet.
    current_chapter = models.ForeignKey('curriculum.Chapter', on_delete=models.SET_NULL, null=True, blank=True)
    progress_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Progress for {self.user.username}"
