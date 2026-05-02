import os
import django
import sys
import json

# 1. Setup Django Environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import CustomUser, LearningPath, LearningPathItem
from apps.subjects.models import Subject
from apps.curriculum.models import Chapter, Lesson
from apps.quiz.models import Quiz, Question, Answer, QuizSubmission
from apps.users.internal_views import create_learning_path
from django.test import RequestFactory

def run_demo():
    print("--- Starting Learning Path Simulation (Demo) ---")

    # 1. Create Mock Data
    user = CustomUser.objects.filter(is_superuser=True).first()
    if not user:
        user = CustomUser.objects.create_superuser('admin_demo', 'admin@demo.com', 'password123')
    
    subject, _ = Subject.objects.get_or_create(name="Math (Demo)", grade_level=12)
    
    chapters_data = [
        ("Functions", "Fundamentals of derivatives and graphing."),
        ("Integrals", "Antiderivatives and applications."),
        ("Complex Numbers", "Basic concepts and operations.")
    ]
    
    for title, desc in chapters_data:
        ch, _ = Chapter.objects.get_or_create(subject=subject, title=title, defaults={'description': desc, 'order_num': 0})
        Lesson.objects.get_or_create(chapter=ch, title=f"Theory: {title}", defaults={'content': 'Lesson content...', 'order_num': 1})
        Lesson.objects.get_or_create(chapter=ch, title=f"Practice: {title}", defaults={'content': 'Exercise content...', 'order_num': 2})

    print(f"OK: Mock data prepared for: {subject.name}")

    # 2. Mock Pre-test
    quiz, _ = Quiz.objects.get_or_create(
        subject=subject, quiz_type='PRE_TEST', 
        defaults={'title': 'Math Grade 12 Pre-test', 'passing_score': 50}
    )
    
    # 3. Mock AI Analysis Result
    # User is WEAK in 'Functions' and 'Integrals', but STRONG in 'Complex Numbers'
    mock_ai_payload = {
        "user_id": user.id,
        "subject_id": subject.id,
        "score": 45.0,
        "strategy": "standard",
        "ai_feedback": "You need to focus on Functions and Integrals. Complex Numbers are fine.",
        "chapter_scores": {
            "Functions": 20.0,
            "Integrals": 60.0,
            "Complex Numbers": 95.0
        }
    }

    print("\nAI is analyzing your test performance...")
    print(f"Score: {mock_ai_payload['score']}%")
    print(f"Strategy: {mock_ai_payload['strategy']}")

    # 4. Trigger Learning Path Generation
    factory = RequestFactory()
    request = factory.post('/api/internal/create-learning-path/', 
                          data=json.dumps(mock_ai_payload), 
                          content_type='application/json')
    request.headers = {'X-Internal-Key': 'internal-service-key-2024'}

    response = create_learning_path(request)
    result = json.loads(response.content)

    if result['status'] == 'ok':
        print(f"\nLearning Path created successfully! (ID: {result['learning_path_id']})")
        
        path = LearningPath.objects.get(id=result['learning_path_id'])
        items = LearningPathItem.objects.filter(learning_path=path).order_by('order_num')
        
        print(f"\nPersonalized Curriculum Structure for {user.username}:")
        print("-" * 60)
        for item in items:
            status = "OPEN" if item.is_unlocked else "LOCKED"
            label = f"{item.lesson.title}" if item.lesson else f"Quiz: {item.quiz.title}"
            print(f"{item.order_num + 1}. [{item.item_type}] {label} ({status})")
        print("-" * 60)
        print("\nNote: 'Complex Numbers' (High Score) was SKIPPED by AI.")
        print("'Functions' (Low Score) has full theory lessons.")
    else:
        print(f"Error: {result.get('message')}")

if __name__ == "__main__":
    run_demo()
