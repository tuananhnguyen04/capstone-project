import os, django, sys, re
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from apps.quiz.models import Question, Answer
from django.db.models import Count

def deep_audit():
    print("🔬 --- KET QUA KIEM DINH CHUYEN SAU (DEEP AUDIT) ---")
    total_q = Question.objects.count()
    print(f"📊 Tong so cau hoi trong DB: {total_q}")

    # 1. Kiem tra cau hoi "Vo nghia" (Placeholder)
    placeholders = Question.objects.filter(question_text__icontains="Cau hoi") | \
                   Question.objects.filter(question_text__icontains="mục tiêu")
    print(f"⚠️ Cau hoi gia/vô nghia: {placeholders.count()}")

    # 2. Kiem tra so luong dap an (Phai du 4)
    bad_answer_count = 0
    for q in Question.objects.annotate(num_answers=Count('answers')):
        if q.num_answers != 4:
            bad_answer_count += 1
    print(f"⚠️ Cau hoi thieu/thua dap an (Khac 4): {bad_answer_count}")

    # 3. Kiem tra logic Dap an dung (Phai co duy nhat 1)
    invalid_logic_count = 0
    for q in Question.objects.all():
        correct_count = q.answers.filter(is_correct=True).count()
        if correct_count != 1:
            invalid_logic_count += 1
    print(f"⚠️ Cau hoi sai logic (Co {invalid_logic_count} cau khong co hoac >1 dap an dung)")

    # 4. Kiem tra loi LaTeX (Kiem tra cac dau $ khong can doi)
    latex_errors = 0
    for q in Question.objects.filter(question_text__contains="$"):
        if q.question_text.count("$") % 2 != 0:
            latex_errors += 1
    print(f"⚠️ Cau hoi loi cu phap LaTeX: {latex_errors}")

    # 5. Kiem tra trung lap noi dung
    duplicates = Question.objects.values('question_text').annotate(name_count=Count('question_text')).filter(name_count__gt=1)
    print(f"⚠️ Noi dung cau hoi bi trung lap: {duplicates.count()}")

    print("\n--- NHAN XET CUA SENIOR REVIEWER ---")
    if placeholders.count() > 0 or invalid_logic_count > 0 or bad_answer_count > 0:
        print("❌ KET LUAN: Database hien tai ĐANG NHIEM DOC (Corrupted).")
        print("Goi y: Can xoa bo toan bo cac cau hoi loi va chay lai Engine AI RAG de dam bao chat luong.")
    else:
        print("✅ KET LUAN: Database Sach và dat chuan pedagogical.")

if __name__ == "__main__":
    deep_audit()
