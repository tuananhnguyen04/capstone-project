from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Quiz, QuizSubmission
from .serializers import QuizSerializer, QuizSubmissionSerializer

class QuizDetailView(generics.RetrieveAPIView):
    queryset = Quiz.objects.prefetch_related('questions').all()
    serializer_class = QuizSerializer
    permission_classes = [permissions.IsAuthenticated]

class QuizListView(generics.ListAPIView):
    # queryset = Quiz.objects.all() # Sẽ lọc theo subject_id
    serializer_class = QuizSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        subject_id = self.request.query_params.get('subject_id')
        if subject_id:
            return Quiz.objects.filter(subject_id=subject_id)
        return Quiz.objects.all()

class QuizSubmissionView(generics.CreateAPIView):
    serializer_class = QuizSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
