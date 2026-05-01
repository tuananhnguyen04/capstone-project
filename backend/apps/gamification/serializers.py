from rest_framework import serializers
from .models import DailyQuest, Badge, UserBadge, StoreItem, UserInventory
from django.contrib.auth import get_user_model

User = get_user_model()

class DailyQuestSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    class Meta:
        model = DailyQuest
        fields = ['id', 'title', 'question_text', 'options', 'correct_answer', 'explanation', 'grade_level', 'date', 'subject', 'subject_name', 'floor_level']

class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = '__all__'

class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)
    class Meta:
        model = UserBadge
        fields = ['badge', 'earned_at']

class StoreItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = StoreItem
        fields = '__all__'

class UserInventorySerializer(serializers.ModelSerializer):
    item = StoreItemSerializer(read_only=True)
    class Meta:
        model = UserInventory
        fields = ['id', 'item', 'quantity', 'acquired_at', 'is_used']

class LeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'total_xp', 'current_streak', 'gems', 'rank']
