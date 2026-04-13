from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChapterViewSet, LessonViewSet

router = DefaultRouter()
router.register(r'chapters', ChapterViewSet, basename='chapter')
router.register(r'lessons', LessonViewSet, basename='lesson')

urlpatterns = [
    path('', include(router.urls)),
]
