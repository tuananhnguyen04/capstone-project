import os
import httpx
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Quiz, Question, Answer, QuizSubmission
from .serializers import (
    QuizSerializer, QuizSubmissionSerializer,
    PreTestSubmitSerializer, QuestionWithAnswerSerializer
)
from .services import AIEvaluatorService

AI_SERVICE_URL = os.environ.get("AI_SERVICE_URL", "http://edututor_ai:8001")
AI_SERVICE_KEY = os.environ.get("AI_SERVICE_KEY", "dev-ai-key-edututor-2024")
AI_HEADERS = {"X-AI-Service-Key": AI_SERVICE_KEY}


# ─── Practice Quiz APIs (đã có) ───────────────────────────────────────────────

class QuizDetailView(generics.RetrieveAPIView):
    queryset = Quiz.objects.prefetch_related('questions__answers').all()
    serializer_class = QuizSerializer
    permission_classes = [permissions.IsAuthenticated]


class QuizListView(generics.ListAPIView):
    serializer_class = QuizSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        subject_id = self.request.query_params.get('subject_id')
        quiz_type = self.request.query_params.get('quiz_type', 'PRACTICE')
        qs = Quiz.objects.all()
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        if quiz_type:
            qs = qs.filter(quiz_type=quiz_type)
        return qs


class QuizSubmissionView(generics.CreateAPIView):
    serializer_class = QuizSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ─── Pre-Test APIs (mới) ──────────────────────────────────────────────────────

class PreTestView(APIView):
    """
    GET /api/quiz/pre-test/?subject_id=<id>
    Lấy bộ câu hỏi pre-test. Nếu chưa có trong DB → AI sinh tự động.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        subject_id = request.query_params.get('subject_id')
        if not subject_id:
            return Response({"error": "subject_id là bắt buộc."}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Tìm pre-test đã tồn tại cho môn này
        quiz = Quiz.objects.prefetch_related('questions__answers').filter(
            subject_id=subject_id,
            quiz_type='PRE_TEST'
        ).first()

        if not quiz:
            # 2. Gọi AI Service sinh câu hỏi
            try:
                from apps.subjects.models import Subject
                subject = Subject.objects.get(id=subject_id)

                # Gọi synchronous vì Django view không dùng async
                response = httpx.post(
                    f"{AI_SERVICE_URL}/api/v1/generate-pretest",
                    json={
                        "subject_name": subject.name,
                        "grade_level": subject.grade_level,
                        "num_questions": 10
                    },
                    headers=AI_HEADERS,
                    timeout=60.0
                )
                response.raise_for_status()
                ai_data = response.json()

                # 3. Lưu Quiz vào DB
                quiz = self._save_ai_quiz(ai_data, subject)

            except httpx.RequestError as e:
                return Response(
                    {"error": f"Không thể kết nối AI Service: {str(e)}"},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            except Exception as e:
                return Response(
                    {"error": f"Lỗi tạo pre-test: {str(e)}"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        return Response(QuizSerializer(quiz).data)

    def _save_ai_quiz(self, ai_data, subject):
        """Lưu câu hỏi AI sinh vào database."""
        quiz = Quiz.objects.create(
            subject=subject,
            quiz_type='PRE_TEST',
            title=f"Pre-Test: {subject.name} Lớp {subject.grade_level}",
            description="Bài kiểm tra đầu vào để AI xây dựng lộ trình học tập phù hợp.",
            difficulty='MIXED',
            passing_score=50,
            chapter_coverage=[q.get('chapter_title', '') for q in ai_data.get('questions', [])]
        )

        for i, q_data in enumerate(ai_data.get('questions', []), start=1):
            question = Question.objects.create(
                quiz=quiz,
                question_text=q_data['question'],
                question_type='MCQ',
                chapter_title=q_data.get('chapter_title', ''),
                explanation=q_data.get('explanation', ''),
                order_num=i
            )
            for j, option_text in enumerate(q_data.get('options', [])):
                Answer.objects.create(
                    question=question,
                    answer_text=option_text,
                    is_correct=(j == q_data.get('correct_index', 0)),
                    order_num=j
                )

        return Quiz.objects.prefetch_related('questions__answers').get(id=quiz.id)


class PreTestSubmitView(APIView):
    """
    POST /api/quiz/pre-test/submit/
    Nộp bài pre-test. Tính điểm → lưu submission → kích hoạt AI Evaluator.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PreTestSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        quiz_id = serializer.validated_data['quiz_id']
        user_answers = serializer.validated_data['answers']  # {str(question_id): answer_id}

        try:
            quiz = Quiz.objects.prefetch_related('questions__answers').get(
                id=quiz_id, quiz_type='PRE_TEST'
            )
        except Quiz.DoesNotExist:
            return Response({"error": "Pre-test không tồn tại."}, status=status.HTTP_404_NOT_FOUND)

        # ── Tính điểm & xác định điểm số từng chương ────────────────────────
        questions = list(quiz.questions.prefetch_related('answers').all())
        total = len(questions)
        correct_count = 0
        wrong_chapters = []
        answers_data = {}
        # NEW: Per-chapter scoring {chapter_title: {"correct": n, "total": n}}
        chapter_stats: dict = {}

        for question in questions:
            chosen_answer_id = user_answers.get(str(question.id))
            answers_data[str(question.id)] = chosen_answer_id

            ch = question.chapter_title or "Kiến thức chung"
            if ch not in chapter_stats:
                chapter_stats[ch] = {"correct": 0, "total": 0}
            chapter_stats[ch]["total"] += 1

            correct_answer = question.answers.filter(is_correct=True).first()
            if correct_answer and chosen_answer_id == correct_answer.id:
                correct_count += 1
                chapter_stats[ch]["correct"] += 1
            else:
                if ch not in wrong_chapters:
                    wrong_chapters.append(ch)

        # Convert to chapter_scores: {chapter_title: score_pct (0-100)}
        chapter_scores = {
            ch: round((stats["correct"] / stats["total"]) * 100, 1)
            for ch, stats in chapter_stats.items()
        }

        score = round((correct_count / total) * 100, 2) if total > 0 else 0
        passed = score >= quiz.passing_score

        # ── Lưu submission ────────────────────────────────────────────────────
        submission = QuizSubmission.objects.create(
            user=request.user,
            quiz=quiz,
            score=score,
            answers_data=answers_data,
            wrong_chapters=wrong_chapters,
            passed=passed
        )

        # ── Kích hoạt AI Evaluator (via Service) ──────────────────────────────
        AIEvaluatorService.trigger_pretest_evaluation(
            user_id=request.user.id,
            subject_id=quiz.subject_id,
            subject_name=quiz.subject.name,
            grade_level=request.user.grade_level,
            score=score,
            wrong_chapters=wrong_chapters,
            chapter_scores=chapter_scores
        )

        return Response({
            "submission_id": submission.id,
            "score": score,
            "correct_count": correct_count,
            "total_questions": total,
            "passed": passed,
            "wrong_chapters": wrong_chapters,
            "message": "AI đang phân tích và tạo lộ trình học tập cho bạn..."
        }, status=status.HTTP_201_CREATED)


class PreTestResultView(APIView):
    """
    GET /api/quiz/pre-test/result/<submission_id>/
    Polling endpoint: Kiểm tra LearningPath đã được tạo chưa dựa trên submission.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, submission_id):
        from django.shortcuts import get_object_or_404
        from .models import QuizSubmission
        from apps.users.models import LearningPath

        submission = get_object_or_404(QuizSubmission, id=submission_id, user=request.user)
        subject_id = submission.quiz.subject_id

        path = LearningPath.objects.filter(
            user=request.user,
            subject_id=subject_id
        ).first()

        if not path or path.status == 'PENDING':
            return Response({
                "score": submission.score,
                "evaluator_status": "evaluating",
                "learning_path_id": None
            })

        # Khi đã hoàn thành -> trả về kết quả chi tiết
        questions = submission.quiz.questions.prefetch_related('answers').all()
        q_serializer = QuestionWithAnswerSerializer(questions, many=True)

        return Response({
            "score": submission.score,
            "evaluator_status": "completed",
            "learning_path_id": path.id,
            "subject_id": path.subject_id,
            "subject_name": path.subject.name,
            "ai_feedback": path.ai_feedback,
            "questions": q_serializer.data,
            "user_answers": submission.answers_data,   # {str(question_id): answer_id}
            "correct_count": submission.quiz.questions.count() - len(submission.wrong_chapters) # Ước tính hoặc tính chính xác hơn nếu cần
        })
