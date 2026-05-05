"""
Internal API — Chỉ AI Service gọi được, xác thực bằng X-Internal-Key header.
Endpoint này nhận kết quả từ AI Evaluator và tạo LearningPath + LearningPathItems.
"""
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json

INTERNAL_API_KEY = os.environ.get("INTERNAL_API_KEY", "internal-service-key-2024")


def _check_internal_key(request):
    key = request.headers.get("X-Internal-Key", "")
    return key == INTERNAL_API_KEY


@csrf_exempt
@require_POST
def create_learning_path(request):
    """
    POST /api/internal/create-learning-path/
    Nhận data từ AI Evaluator → tạo LearningPath + LearningPathItems.

    Body:
    {
        "user_id": 1,
        "subject_id": 2,
        "score": 65.0,
        "strategy": "standard",
        "ai_feedback": "...",
        "wrong_chapters": ["Hàm số bậc hai", "Đạo hàm"]
    }
    """
    if not _check_internal_key(request):
        return JsonResponse({"error": "Unauthorized"}, status=401)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    user_id = data.get("user_id")
    subject_id = data.get("subject_id")
    score = data.get("score", 0)
    strategy = data.get("strategy", "standard")
    ai_feedback = data.get("ai_feedback", "")
    wrong_chapters = data.get("wrong_chapters", [])
    chapter_scores = data.get("chapter_scores", {})  # {"Tên chương": score_pct}

    if not user_id or not subject_id:
        return JsonResponse({"error": "user_id và subject_id là bắt buộc."}, status=400)

    from apps.users.models import LearningPath, LearningPathItem, CustomUser
    from apps.subjects.models import Subject
    from apps.curriculum.models import Chapter, Lesson
    from apps.quiz.models import Quiz

    try:
        user = CustomUser.objects.get(id=user_id)
        subject = Subject.objects.get(id=subject_id)
    except (CustomUser.DoesNotExist, Subject.DoesNotExist) as e:
        return JsonResponse({"error": str(e)}, status=404)

    import traceback
    try:
        # ── Tạo hoặc cập nhật LearningPath ───────────────────────────────────────
        path, created = LearningPath.objects.get_or_create(
            user=user,
            subject=subject,
            defaults={
                "pre_test_score": score,
                "strategy": strategy,
                "ai_feedback": ai_feedback,
                "status": "ACTIVE",
            }
        )

        if not created:
            path.pre_test_score = score
            path.strategy = strategy
            path.ai_feedback = ai_feedback
            path.status = "ACTIVE"
            path.save()
            path.items.all().delete()

        # ── Helpers: Fuzzy matching và tầng ưu tiên ──────────────────────────────
        def fuzzy_match_score(chapter_db_title: str, ai_scores: dict) -> float:
            """
            Tìm điểm số gần đúng nhất cho một chương DB trong dict AI scores.
            Trả về điểm nếu tìm thấy, hoặc 100.0 (giả định đã ổn) nếu không có.
            """
            ch_lower = chapter_db_title.strip().lower()

            # 1. Khớp chính xác
            for ai_ch, ch_score in ai_scores.items():
                if ai_ch.strip().lower() == ch_lower:
                    return ch_score

            # 2. Khớp một chiều: tên DB chứa trong tên AI hoặc ngược lại
            for ai_ch, ch_score in ai_scores.items():
                ai_lower = ai_ch.strip().lower()
                if ch_lower in ai_lower or ai_lower in ch_lower:
                    return ch_score

            # 3. Khớp từ khóa: ≥50% từ trong tên DB tìm thấy trong tên AI
            db_words = set(ch_lower.split())
            for ai_ch, ch_score in ai_scores.items():
                ai_words = set(ai_ch.strip().lower().split())
                if db_words and len(db_words & ai_words) / len(db_words) >= 0.5:
                    return ch_score

            # Không tìm thấy: coi như đạt (không thêm vào path)
            return 100.0

        # ── Xây dựng LearningPathItems theo chiến lược phân tầng ─────────────────
        order = 0
        items_created = 0
        all_chapters = Chapter.objects.filter(subject=subject).order_by('order_num')
        print(f"DEBUG: Found {all_chapters.count()} chapters for subject {subject.id}")
        print(f"DEBUG: chapter_scores from AI = {chapter_scores}")

        for chapter in all_chapters:
            # Lấy điểm số của chương này từ AI (fuzzy match)
            ch_score = fuzzy_match_score(chapter.title, chapter_scores)

            # ── Quyết định phân tầng dựa trên điểm chương + chiến lược ──
            # Tầng 1 — Rất yếu (<50%): Học bài + Làm quiz
            # Tầng 2 — Trung bình (50-79%): Chỉ làm quiz ôn tập
            # Tầng 3 — Ổn (≥80%): Bỏ qua
            if strategy == "foundation":
                # Foundation: thêm TẤT CẢ chương, ưu tiên chương yếu lên đầu
                should_add_lessons = True
                should_add_quiz = True
            elif strategy == "advanced":
                # Advanced: Chỉ quiz cho chương yếu/trung bình
                should_add_lessons = False
                should_add_quiz = ch_score < 80
            else:  # standard
                if ch_score < 50:
                    # Rất yếu → học bài + quiz
                    should_add_lessons = True
                    should_add_quiz = True
                elif ch_score < 80:
                    # Trung bình → chỉ quiz ôn tập
                    should_add_lessons = False
                    should_add_quiz = True
                else:
                    # Đã ổn → bỏ qua
                    should_add_lessons = False
                    should_add_quiz = False

            print(f"DEBUG: Chapter '{chapter.title}' | ai_score={ch_score}% | lessons={should_add_lessons} | quiz={should_add_quiz}")

            if should_add_lessons:
                lessons = Lesson.objects.filter(chapter=chapter).order_by('order_num')
                for lesson in lessons:
                    # Tạo bước Bài học lớn (Tổng quan)
                    LearningPathItem.objects.create(
                        learning_path=path,
                        item_type='LESSON',
                        lesson=lesson,
                        order_num=order,
                        is_unlocked=(order == 0),
                    )
                    order += 1
                    items_created += 1

                    # MỚI: Tạo các bước cho từng Mục kiến thức nhỏ (Topic) bên trong
                    topics = lesson.topics.all().order_by('order_num')
                    for topic in topics:
                        LearningPathItem.objects.create(
                            learning_path=path,
                            item_type='TOPIC',
                            topic=topic,
                            order_num=order,
                            is_unlocked=False, # Sẽ mở khóa sau khi xong Lesson hoặc Topic trước
                        )
                        order += 1
                        items_created += 1

            if should_add_quiz:
                post_quizzes = Quiz.objects.filter(subject=subject, quiz_type='POST_TEST')
                post_quiz = None
                for q in post_quizzes:
                    coverage = q.chapter_coverage
                    if isinstance(coverage, list) and chapter.title in coverage:
                        post_quiz = q
                        break

                if post_quiz:
                    LearningPathItem.objects.create(
                        learning_path=path,
                        item_type='QUIZ',
                        quiz=post_quiz,
                        order_num=order,
                        is_unlocked=(order == 0),
                    )
                    order += 1
                    items_created += 1

        if items_created == 0:
            print(f"⚠️ [Internal] Không tìm thấy content để tạo items cho subject {subject_id}.")
            print(f"Note: No content found to create items for subject {subject_id}.")

        print(f"[Internal] LearningPath #{path.id} created {items_created} items for user {user_id} ({strategy})")

        return JsonResponse({
            "status": "ok",
            "learning_path_id": path.id,
            "items_created": items_created,
            "strategy": strategy,
        })

    except Exception as e:
        print(f"!!! [Internal Error] {str(e)}")
        import traceback
        traceback.print_exc()
        return JsonResponse({"status": "error", "message": str(e)}, status=500)


@csrf_exempt
def get_learning_path_progress(request):
    """
    GET /api/internal/learning-path/progress/?user_id=1&subject_id=2
    """
    if not _check_internal_key(request):
        return JsonResponse({"error": "Unauthorized"}, status=401)

    user_id = request.GET.get("user_id")
    subject_id = request.GET.get("subject_id")

    if not user_id or not subject_id:
        return JsonResponse({"error": "missing params"}, status=400)

    from apps.users.models import LearningPath, LearningProgress
    from apps.users.serializers import LearningPathSerializer

    try:
        path = LearningPath.objects.prefetch_related('items__lesson', 'items__quiz').get(
            user_id=user_id, subject_id=subject_id
        )
        # Use existing serializer to get items and their status
        # We need to pass mock request or manually handle it since we are in internal view
        data = LearningPathSerializer(path, context={'request': type('obj', (object,), {'user': path.user})}).data
        return JsonResponse(data)
    except LearningPath.DoesNotExist:
        return JsonResponse({"error": "Path not found"}, status=404)


@csrf_exempt
def get_pretest_results(request):
    """
    GET /api/internal/learning-path/pre-test-results/?user_id=1&subject_id=2
    Lấy chi tiết bài pre-test cuối cùng của user cho môn học này.
    """
    if not _check_internal_key(request):
        return JsonResponse({"error": "Unauthorized"}, status=401)

    user_id = request.GET.get("user_id")
    subject_id = request.GET.get("subject_id")

    if not user_id or not subject_id:
        return JsonResponse({"error": "missing params"}, status=400)

    from apps.quiz.models import QuizSubmission, Question
    from apps.quiz.serializers import QuestionWithAnswerSerializer

    try:
        # Tìm submission gần nhất của Pre-test môn này
        submission = QuizSubmission.objects.filter(
            user_id=user_id,
            quiz__subject_id=subject_id,
            quiz__quiz_type='PRE_TEST'
        ).order_by('-submitted_at').first()

        if not submission:
            return JsonResponse({"error": "No pre-test submission found"}, status=404)

        questions = submission.quiz.questions.prefetch_related('answers').all()
        q_data = QuestionWithAnswerSerializer(questions, many=True).data

        return JsonResponse({
            "score": float(submission.score or 0),
            "submitted_at": submission.submitted_at,
            "user_answers": submission.answers_data,
            "wrong_chapters": submission.wrong_chapters,
            "questions": q_data
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
@require_POST
def update_item_status(request):
    """
    POST /api/internal/learning-path/item/complete/
    Body: {"user_id": 1, "item_id": 10}
    """
    if not _check_internal_key(request):
        return JsonResponse({"error": "Unauthorized"}, status=401)

    try:
        data = json.loads(request.body)
        user_id = data.get("user_id")
        item_id = data.get("item_id")
        
        from apps.users.models import LearningPathItem, LearningProgress, CustomUser
        from django.utils import timezone

        item = LearningPathItem.objects.get(id=item_id)
        user = CustomUser.objects.get(id=user_id)

        progress, _ = LearningProgress.objects.get_or_create(user=user, learning_path_item=item)
        progress.status = 'COMPLETED'
        progress.completed_at = timezone.now()
        progress.save()

        # Unlock next
        next_item = LearningPathItem.objects.filter(
            learning_path=item.learning_path,
            order_num=item.order_num + 1
        ).first()
        if next_item:
            next_item.is_unlocked = True
            next_item.save()

        return JsonResponse({"status": "ok", "next_item_id": next_item.id if next_item else None})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

