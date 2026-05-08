import os
import time
import subprocess
import django
from datetime import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.curriculum.models import Lesson, Chapter, Topic
from apps.quiz.models import Question
from apps.subjects.models import Subject

LOG_FILE = "overnight_log.txt"

def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_msg = f"[{timestamp}] {msg}"
    print(full_msg)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(full_msg + "\n")

def check_status():
    subjects_count = Subject.objects.count()
    chapters_count = Chapter.objects.count()
    lessons_count = Lesson.objects.count()
    topics_count = Topic.objects.count()
    quizzes_count = Question.objects.count()
    topics_with_q = Topic.objects.filter(questions__isnull=False).distinct().count()
    
    log(f"STATUS REPORT:")
    log(f"   Subjects: {subjects_count}")
    log(f"   Chapters: {chapters_count}")
    log(f"   Lessons:  {lessons_count}")
    log(f"   Topics:   {topics_count} (Covered: {topics_with_q})")
    log(f"   Quizzes:  {quizzes_count}")
    
    return topics_count, topics_with_q

def run_seeding(limit=20):
    log(f"Starting Seeding (limit={limit})...")
    # Using python manage.py to ensure django environment
    try:
        res = subprocess.run(
            ["python", "manage.py", "seed_ai_questions", f"--limit={limit}"],
            capture_output=True, text=True, encoding="utf-8", timeout=1200
        )
        log("Seeding finished.")
        if res.stderr:
            log(f"Seeding Stderr: {res.stderr[:200]}")
    except Exception as e:
        log(f"Seeding Error: {e}")

def main():
    log("=== EduTutor Overnight Watchdog Started ===")
    
    # First seeding run
    run_seeding(limit=30)
    
    while True:
        total_topics, covered_topics = check_status()
        
        # If we have topics but some are missing questions, seed more
        if total_topics > covered_topics:
            run_seeding(limit=20)
        
        # Continuous seeding with minimal break
        log("Short break before next batch (10s)...")
        time.sleep(10) 

if __name__ == "__main__":
    main()
