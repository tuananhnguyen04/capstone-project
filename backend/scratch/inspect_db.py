import os
import sys
import django

# Add app to path
sys.path.append('/app')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.quiz.models import QuizSubmission
from apps.users.models import CustomUser

def inspect_user_submissions(user_id):
    try:
        user = CustomUser.objects.get(id=user_id)
        submissions = QuizSubmission.objects.filter(user=user).order_by('-submitted_at')
        print(f"User: {user.username} (ID: {user_id})")
        print(f"Total Submissions: {submissions.count()}")
        
        for sub in submissions:
            print(f"\n--- Submission ID: {sub.id} ---")
            print(f"Quiz: {sub.quiz.title} (Type: {sub.quiz.quiz_type}, Subject: {sub.quiz.subject.name})")
            print(f"Score: {sub.score}%")
            print(f"Answers Data: {sub.answers_data}")
            
            questions = sub.quiz.questions.all()
            print(f"Quiz Questions Count: {questions.count()}")
            for q in questions:
                user_ans = sub.answers_data.get(str(q.id))
                print(f"  QID {q.id}: User Answer ID: {user_ans}")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_user_submissions(10)
