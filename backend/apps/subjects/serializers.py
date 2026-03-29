from rest_framework import serializers
from .models import Subject
from apps.curriculum.models import Chapter, Lesson

class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'content', 'order_num']

class ChapterSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    class Meta:
        model = Chapter
        fields = ['id', 'title', 'description', 'order_num', 'lessons']

class SubjectSerializer(serializers.ModelSerializer):
    chapters = ChapterSerializer(many=True, read_only=True)
    class Meta:
        model = Subject
        fields = ['id', 'name', 'description', 'icon_url', 'chapters']
