from rest_framework import serializers
from .models import Subject, SubjectDocument
from apps.curriculum.models import Chapter, Lesson

# --- NEW: Serializers for Chapters/Lessons within a Document (PDF) ---
class SubjectDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubjectDocument
        fields = ['id', 'title', 'content', 'pdf_file', 'uploaded_at']

# --- EXISTING: Serializers for text-based Curriculum ---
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
    documents = SubjectDocumentSerializer(many=True, read_only=True)
    class Meta:
        model = Subject
        fields = ['id', 'name', 'grade_level', 'description', 'icon_url', 'page_offset', 'chapters', 'documents']
