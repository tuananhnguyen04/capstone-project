
import os
import django
import sys
from pathlib import Path

# Setup Django environment
sys.path.append("/app")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.quiz.models import QuizSubmission, Question
from apps.users.models import CustomUser
from django.db.models import Q

def inspect_student_data(student_id=10, subject_name="Toán học"):
    print(f"--- KIỂM TRA DỮ LIỆU HỌC SINH (ID: {student_id}) ---")
    
    # 1. Tìm user
    user = CustomUser.objects.filter(id=student_id).first()
    if not user:
        print(f"ERROR: Không tìm thấy học sinh ID {student_id}")
        return
    print(f"Học sinh: {user.username} (ID: {user.id})")

    # 2. Tìm các bài thi gần đây
    short_name = subject_name.split()[0]
    submissions = QuizSubmission.objects.filter(user_id=student_id).filter(
        Q(quiz__subject__name__icontains=subject_name) |
        Q(quiz__subject__name__icontains=short_name)
    ).order_by('-submitted_at')[:10]

    print(f"Tìm thấy {submissions.count()} bài thi gần đây của môn '{subject_name}'")

    if submissions.count() == 0:
        # Thử tìm tất cả bài thi không phân biệt môn
        all_subs = QuizSubmission.objects.filter(user_id=student_id).order_by('-submitted_at')
        print(f"Tổng số bài thi của học sinh này trên toàn hệ thống: {all_subs.count()}")
        for s in all_subs[:5]:
            print(f"- Bài thi: {s.quiz.title} | Môn: {s.quiz.subject.name} | Điểm: {s.score} | Ngày: {s.submitted_at}")
        return

    for i, sub in enumerate(submissions, 1):
        print(f"\n{i}. Bài thi: {sub.quiz.title} (ID: {sub.id})")
        print(f"   Môn: {sub.quiz.subject.name} | Điểm: {sub.score} | Ngày: {sub.submitted_at}")
        
        answers_data = sub.answers_data or {}
        q_ids = [int(qid) for qid in answers_data.keys() if qid.isdigit()]
        print(f"   Số câu hỏi trong bài: {len(q_ids)}")
        
        wrong_count = 0
        questions = Question.objects.filter(id__in=q_ids).prefetch_related('answers')
        for q in questions:
            user_ans_id = answers_data.get(str(q.id))
            correct_ans = q.answers.filter(is_correct=True).first()
            
            if not user_ans_id or (correct_ans and int(user_ans_id) != correct_ans.id):
                wrong_count += 1
                if wrong_count <= 2: # In thử 2 câu đầu
                    print(f"      - SAI: {q.question_text[:50]}...")
                    print(f"        Bạn chọn: {user_ans_id} | Đúng: {correct_ans.id if correct_ans else 'N/A'}")
        
        print(f"   => Tổng số câu sai tìm thấy: {wrong_count}")

if __name__ == "__main__":
    inspect_student_data(10, "Toán học")
    print("\n" + "="*50 + "\n")
    inspect_student_data(10, "Vật lý")
    print("\n" + "="*50 + "\n")
    inspect_student_data(10, "Vật lí")
