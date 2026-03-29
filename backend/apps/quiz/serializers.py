from rest_framework import serializers
from .models import Quiz, Question, QuizSubmission

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'question_text', 'question_type', 'order_num']

class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    class Meta:
        model = Quiz
        fields = ['id', 'subject', 'title', 'description', 'difficulty', 'questions']

class QuizSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizSubmission
        fields = ['id', 'user', 'quiz', 'score', 'submitted_at']
        read_only_fields = ['user', 'submitted_at']
