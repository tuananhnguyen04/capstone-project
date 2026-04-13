from rest_framework import serializers
from .models import DailyQuest, Badge, UserBadge
from django.contrib.auth import get_user_model

User = get_user_model()

class DailyQuestSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    class Meta:
        model = DailyQuest
        fields = ['id', 'title', 'question_text', 'options', 'correct_answer', 'explanation', 'grade_level', 'date', 'subject', 'subject_name']

class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = '__all__'

class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)
    class Meta:
        model = UserBadge
        fields = ['badge', 'earned_at']

class LeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'points', 'streak', 'rank']
