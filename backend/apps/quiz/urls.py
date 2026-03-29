from django.urls import path
from .views import QuizListView, QuizDetailView, QuizSubmissionView

urlpatterns = [
    path('', QuizListView.as_view(), name='quiz-list'),
    path('<int:pk>/', QuizDetailView.as_view(), name='quiz-detail'),
    path('submit/', QuizSubmissionView.as_view(), name='quiz-submit'),
]
