from django.urls import path
from .views import (
    QuizListView, QuizDetailView, QuizSubmissionView,
    PreTestView, PreTestSubmitView, PreTestResultView,
)

urlpatterns = [
    # Practice quiz
    path('', QuizListView.as_view(), name='quiz-list'),
    path('<int:pk>/', QuizDetailView.as_view(), name='quiz-detail'),
    path('submit/', QuizSubmissionView.as_view(), name='quiz-submit'),

    # Pre-test flow (New Diagnostic Features)
    path('pre-test/', PreTestView.as_view(), name='pre-test'),
    path('pre-test/submit/', PreTestSubmitView.as_view(), name='pre-test-submit'),
    path('pre-test/result/<int:submission_id>/', PreTestResultView.as_view(), name='pre-test-result'),
]
