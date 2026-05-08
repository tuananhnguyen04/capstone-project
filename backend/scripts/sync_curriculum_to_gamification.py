import os
import django
import sys
import random
from django.utils import timezone

# Setup Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.quiz.models import Question
from apps.gamification.models import DailyQuest
from apps.curriculum.models import Subject

def sync_questions():
    print("--- Starting Curriculum to Gamification Sync ---")
    today = timezone.now().date()
    
    # Get all questions
    questions = Question.objects.select_related(
        'topic__lesson__chapter__subject'
    ).prefetch_related('answers').all()
    
    total = questions.count()
    print(f"Found {total} curriculum questions.")
    
    synced_count = 0
    for q in questions:
        # Resolve metadata
        try:
            subject_obj = q.topic.lesson.chapter.subject
            grade = subject_obj.grade_level
            subject_name = subject_obj.name
        except AttributeError:
            continue
            
        # Format options
        opts_dict = {}
        correct_ans = "A"
        for i, opt in enumerate(q.answers.all()):
            label = chr(65 + i) # A, B, C, D
            opts_dict[label] = opt.answer_text
            if opt.is_correct:
                correct_ans = label
        
        # Assign floor level (1-10) based on Bloom level or random
        # Bloom Level: 1-2 (Rem/Und), 3-4 (App/Ana), 5-6 (Eva/Cre)
        if q.bloom_level <= 2:
            floor = random.randint(1, 4)
        elif q.bloom_level <= 4:
            floor = random.randint(5, 7)
        else:
            floor = random.randint(8, 10)

        # Create DailyQuest
        # Use question text hash or slice to ensure uniqueness across the same topic
        unique_title = f"[{subject_name}] {q.question_text[:100]}..."
        
        quest, created = DailyQuest.objects.update_or_create(
            title=unique_title,
            grade_level=grade,
            defaults={
                "date": today,
                "floor_level": floor,
                "question_text": q.question_text,
                "options": opts_dict,
                "correct_answer": correct_ans,
                "explanation": q.explanation or "Không có giải thích chi tiết."
            }
        )
        
        if created:
            synced_count += 1
            if synced_count % 100 == 0:
                print(f"  Synced {synced_count} questions...")

    print(f"--- Sync Completed! Total {synced_count} new questions added to Gamification bank. ---")

if __name__ == "__main__":
    sync_questions()
