from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.validators import UniqueValidator
from .models import LearningPath, LearningPathItem, LearningProgress

User = get_user_model()

class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'role', 'rank',
            'total_xp', 'grade_level', 'avatar_url', 'full_name',
            'bio', 'date_of_birth', 'current_streak', 'max_streak', 'gems', 'created_at'
        )
        read_only_fields = ('id', 'role', 'rank', 'total_xp', 'gems', 'current_streak', 'max_streak')

class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message="Email đã tồn tại.")]
    )
    password = serializers.CharField(write_only=True, required=True, min_length=6)
    fullName = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ('username', 'password', 'email', 'fullName', 'first_name', 'last_name', 'role')
        extra_kwargs = {
            'username': {'required': False},
            'first_name': {'required': False},
            'last_name': {'required': False}
        }

    def create(self, validated_data):
        email = validated_data['email']
        username = validated_data.get('username')
        full_name = validated_data.get('fullName', '')

        first_name = ""
        last_name = ""
        if full_name:
            parts = full_name.strip().split(' ', 1)
            last_name = parts[0]
            if len(parts) > 1:
                first_name = parts[1]

        if not username:
            username = email.split('@')[0]

        from rest_framework.exceptions import ValidationError
        if User.objects.filter(username=username).exists():
            raise ValidationError({"username": ["Tên đăng nhập này đã tồn tại, vui lòng chọn tên khác."]})

        user = User.objects.create_user(
            username=username,
            email=email,
            password=validated_data['password'],
            role=validated_data.get('role', 'USER'),
            full_name=full_name,
            first_name=first_name,
            last_name=last_name
        )
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

class ResetPasswordConfirmSerializer(serializers.Serializer):
    password = serializers.CharField(min_length=6, write_only=True)
    token = serializers.CharField()
    uidb64 = serializers.CharField()

# ─── Learning Path Serializers ───────────────────────────────────────────────

class LearningPathItemSerializer(serializers.ModelSerializer):
    lesson_title = serializers.SerializerMethodField()
    quiz_title = serializers.SerializerMethodField()
    progress_status = serializers.SerializerMethodField()
    progress_score = serializers.SerializerMethodField()

    class Meta:
        model = LearningPathItem
        fields = [
            'id', 'item_type', 'order_num', 'is_unlocked',
            'lesson', 'lesson_title',
            'quiz', 'quiz_title',
            'progress_status', 'progress_score',
        ]

    def get_lesson_title(self, obj):
        return obj.lesson.title if obj.lesson else None

    def get_quiz_title(self, obj):
        return obj.quiz.title if obj.quiz else None

    def get_progress_status(self, obj):
        request = self.context.get('request')
        if not request:
            return 'NOT_STARTED'
        try:
            user = request.user
            if not user.is_authenticated: return 'NOT_STARTED'
            progress = obj.progress_records.filter(user=user).first()
            return progress.status if progress else 'NOT_STARTED'
        except:
            return 'NOT_STARTED'

    def get_progress_score(self, obj):
        request = self.context.get('request')
        if not request:
            return None
        try:
            user = request.user
            if not user.is_authenticated: return None
            progress = obj.progress_records.filter(user=user).first()
            return float(progress.score) if (progress and progress.score is not None) else None
        except:
            return None

class LearningPathSerializer(serializers.ModelSerializer):
    items = LearningPathItemSerializer(many=True, read_only=True)
    subject_name = serializers.SerializerMethodField()
    completion_percentage = serializers.SerializerMethodField()

    class Meta:
        model = LearningPath
        fields = [
            'id', 'subject', 'subject_name',
            'pre_test_score', 'strategy', 'ai_feedback', 'status',
            'completion_percentage',
            'created_at', 'updated_at',
            'items',
        ]

    def get_subject_name(self, obj):
        return obj.subject.name if obj.subject else None

    def get_completion_percentage(self, obj):
        request = self.context.get('request')
        if not request: return 0
        try:
            user = request.user
            if not user.is_authenticated: return 0
            total = obj.items.count()
            if total == 0: return 0
            completed = LearningProgress.objects.filter(
                user=user,
                learning_path_item__learning_path=obj,
                status='COMPLETED'
            ).count()
            return round((completed / total) * 100, 1)
        except:
            return 0

class LearningProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningProgress
        fields = ['id', 'learning_path_item', 'status', 'score', 'completed_at']
        read_only_fields = ['completed_at']
