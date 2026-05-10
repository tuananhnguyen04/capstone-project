import os, sys, django
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
django.setup()

from apps.users.models import CustomUser, LearningPath, LearningProgress
from apps.quiz.models import QuizSubmission, Question
from apps.curriculum.models import Lesson
from django.db.models import Q
import json

lesson_id = 3058
print(f"Checking Lesson: {lesson_id}")
lesson = Lesson.objects.filter(id=lesson_id).first()
if lesson:
    print(f"Lesson: {lesson.title}")
else:
    print("Lesson not found!")

allowed_q_ids = set(
    Question.objects.filter(
        Q(topic__lesson_id=lesson_id) | Q(topic__lesson__id=lesson_id)
    ).values_list('id', flat=True)
)
print(f"Total allowed questions for lesson {lesson_id} in DB: {len(allowed_q_ids)}")

submissions = QuizSubmission.objects.all().order_by('-submitted_at')[:100]
print(f"Checking {len(submissions)} recent submissions...")
found_wrong = 0

for sub in submissions:
    answers_data = sub.answers_data or {}
    q_ids = [int(qid) for qid in answers_data.keys() if qid.isdigit()]
    
    q_query = Question.objects.filter(id__in=q_ids).filter(id__in=allowed_q_ids)
    if q_query.exists():
        for q in q_query:
            user_ans_id = answers_data.get(str(q.id))
            correct_ans = q.answers.filter(is_correct=True).first()
            if not user_ans_id or (correct_ans and str(user_ans_id) != str(correct_ans.id)):
                found_wrong += 1
                
print(f"Found {found_wrong} wrong answers for this lesson in recent submissions.")
