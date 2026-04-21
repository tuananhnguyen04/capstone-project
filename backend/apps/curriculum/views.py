from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import Chapter, Lesson
from .serializers import ChapterSerializer, LessonSerializer

class ChapterViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows chapters to be viewed.
    """
    queryset = Chapter.objects.all().order_by('order_num')
    serializer_class = ChapterSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Chapter.objects.all().order_by('order_num')
        subject_id = self.request.query_params.get('subject_id', None)
        if subject_id is not None:
            queryset = queryset.filter(subject_id=subject_id)
        return queryset

class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows lessons to be viewed.
    """
    queryset = Lesson.objects.all().order_by('order_num')
    serializer_class = LessonSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Lesson.objects.all().order_by('order_num')
        chapter_id = self.request.query_params.get('chapter_id', None)
        if chapter_id is not None:
            queryset = queryset.filter(chapter_id=chapter_id)
        return queryset
