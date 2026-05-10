import os
import sys
import django

# Add app to path
sys.path.append('/app')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.quiz.models import Question, Quiz

def inspect_question(q_id):
    try:
        q = Question.objects.get(id=q_id)
        print(f"Question ID: {q_id}")
        print(f"Text: {q.question_text[:50]}...")
        print(f"Quiz ID linked to Question: {q.quiz_id}")
        if q.quiz:
            print(f"Quiz Title: {q.quiz.title}")
        else:
            print("Quiz is NULL")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_question(5058)
