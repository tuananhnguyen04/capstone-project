from rest_framework import serializers
from .models import Chapter, Lesson

class LessonSerializer(serializers.ModelSerializer):
    subject_id = serializers.ReadOnlyField(source='chapter.subject.id')

    class Meta:
        model = Lesson
        fields = ['id', 'chapter', 'subject_id', 'title', 'content', 'order_num', 'created_at']

class ChapterSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Chapter
        fields = ['id', 'subject', 'title', 'description', 'order_num', 'created_at', 'lessons']
