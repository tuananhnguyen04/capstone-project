from django.db import models
from django.conf import settings

class AdminActivityLog(models.Model):
    id = models.BigAutoField(primary_key=True)
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activity_logs')
    action = models.CharField(max_length=100, blank=True, null=True)
    target_type = models.CharField(max_length=50, blank=True, null=True)
    target_id = models.IntegerField(blank=True, null=True)
    detail = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'admin_activity_logs'
        indexes = [
            models.Index(fields=['admin'], name='idx_admin_log'),
        ]

    def __str__(self):
        return f"{self.admin.username} - {self.action}"

class UsageStatistic(models.Model):
    stat_date = models.DateField(unique=True)
    total_users = models.IntegerField(default=0)
    active_users = models.IntegerField(default=0)
    total_sessions = models.IntegerField(default=0)
    total_messages = models.BigIntegerField(default=0)
    total_quiz_attempts = models.IntegerField(default=0)
    grade_distribution = models.JSONField(blank=True, null=True)
    subject_chat_counts = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'usage_statistics'

    def __str__(self):
        return f"Stats for {self.stat_date}"
