import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.quiz.models import Question, Quiz
from apps.subjects.models import Subject
from django.db.models import Count, Q

def run_audit():
    print("=== EDUTUTOR AI: DEEP DATABASE AUDIT (V2) ===")
    
    total_q = Question.objects.count()
    print(f"Total Questions in DB: {total_q}")
    
    # 1. Statistics per Subject
    print("\n--- STATISTICS PER SUBJECT ---")
    print(f"{'Subject':<25} | {'Total Q':<8} | {'Bloom 1-2':<9} | {'Bloom 3-4':<9} | {'Bloom 5-6':<9}")
    print("-" * 75)
    
    subjects = Subject.objects.all().order_by('name')
    for s in subjects:
        # Lấy tất cả câu hỏi thuộc về các Quiz của môn này
        q_list = Question.objects.filter(quiz__subject=s)
        total = q_list.count()
        
        if total == 0:
            continue
            
        b12 = q_list.filter(bloom_level__in=[1, 2]).count()
        b34 = q_list.filter(bloom_level__in=[3, 4]).count()
        b56 = q_list.filter(bloom_level__in=[5, 6]).count()
        
        print(f"{s.name[:25]:<25} | {total:<8} | {b12:<9} | {b34:<9} | {b56:<9}")

    # 2. Orphans (No topic linked)
    orphans = Question.objects.filter(topic_id__isnull=True).count()
    print(f"\nTotal Orphans (No topic link): {orphans}")

    # 3. Quality Analysis
    print("\n--- AI STRATEGY CHECK (Bloom Distribution) ---")
    bloom_stats = Question.objects.values('bloom_level').annotate(count=Count('id')).order_by('bloom_level')
    for stat in bloom_stats:
        lvl = stat['bloom_level']
        count = stat['count']
        pct = (count / total_q * 100) if total_q > 0 else 0
        print(f"Bloom Level {lvl}: {count:>4} questions ({pct:>5.1f}%)")

if __name__ == "__main__":
    run_audit()
