from rest_framework import serializers
from .models import Chapter, Lesson

class LessonSerializer(serializers.ModelSerializer):
    subject_id = serializers.ReadOnlyField(source='chapter.subject.id')

    class Meta:
        model = Lesson
        fields = ['id', 'chapter', 'subject_id', 'title', 'content', 'order_num', 'created_at']

class ChapterSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    has_learning_path = serializers.SerializerMethodField()
    learning_path_id = serializers.SerializerMethodField()
    is_mastered = serializers.SerializerMethodField()

    class Meta:
        model = Chapter
        fields = ['id', 'subject', 'title', 'description', 'order_num', 'created_at', 'lessons', 'has_learning_path', 'learning_path_id', 'is_mastered']

    def get_has_learning_path(self, obj):
        request = self.context.get('request')
        user = request.user if request else None
        if not user or user.is_anonymous:
            return False
        from apps.users.models import LearningPath
        return LearningPath.objects.filter(user=user, chapter=obj).exclude(status='LOCKED').exists()

    def get_learning_path_id(self, obj):
        request = self.context.get('request')
        user = request.user if request else None
        if not user or user.is_anonymous:
            return None
        from apps.users.models import LearningPath
        lp = LearningPath.objects.filter(user=user, chapter=obj).exclude(status='LOCKED').first()
        return lp.id if lp else None

    def get_is_mastered(self, obj):
        request = self.context.get('request')
        user = request.user if request else None
        if not user or user.is_anonymous:
            return False
        from apps.users.models import LearningPath
        return LearningPath.objects.filter(user=user, chapter=obj, status='COMPLETED').exists()
