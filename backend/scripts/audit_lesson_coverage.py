import os
import django
import sys
import io

# Fix Unicode for Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject
from apps.curriculum.models import Chapter, Lesson, Topic
from apps.quiz.models import Question

def audit_coverage():
    subjects = Subject.objects.all().order_by('grade_level', 'name')
    
    print("\n" + "=".center(100, "="))
    print(" BÁO CÁO ĐỘ BAO PHỦ CÂU HỎI THEO TỪNG BÀI HỌC ".center(100, " "))
    print("=".center(100, "="))
    
    total_lessons = 0
    covered_lessons = 0
    missing_lessons_list = []

    for s in subjects:
        s_name = s.name.encode('ascii', 'ignore').decode('ascii') # Tránh lỗi in tên môn
        print(f"\n[Môn: {s_name} - Lớp {s.grade_level}]")
        
        chapters = Chapter.objects.filter(subject=s).order_by('order_num')
        for ch in chapters:
            ch_title = ch.title[:40].encode('ascii', 'ignore').decode('ascii')
            print(f"  + Chuong {ch.order_num}: {ch_title}...")
            
            lessons = Lesson.objects.filter(chapter=ch).order_by('order_num')
            for ls in lessons:
                total_lessons += 1
                # Đếm câu hỏi thuộc về lesson này (thông qua topic)
                q_count = Question.objects.filter(topic__lesson=ls).count()
                
                status = "✅ OK" if q_count > 0 else "❌ TRỐNG"
                if q_count > 0:
                    covered_lessons += 1
                else:
                    missing_lessons_list.append(f"{s.name} (Lớp {s.grade_level}) - Chương {ch.order_num} - Bài {ls.order_num}: {ls.title}")
                
                ls_title = ls.title[:40].encode('ascii', 'ignore').decode('ascii')
                print(f"     - Bai {ls.order_num}: {ls_title:<45} | {q_count:>2} cau | {status}")

    print("\n" + "=".center(100, "="))
    print(f" TỔNG KẾT ĐỘ BAO PHỦ ".center(100, " "))
    print(f" - Tổng số bài học: {total_lessons}")
    print(f" - Số bài đã có câu hỏi: {covered_lessons}")
    print(f" - Số bài CÒN TRỐNG: {total_lessons - covered_lessons}")
    print(f" - Tỷ lệ bao phủ: {(covered_lessons/total_lessons)*100:.2f}%")
    print("=".center(100, "="))
    
    if missing_lessons_list:
        print("\nDANH SÁCH CÁC BÀI CẦN BỔ SUNG GẤP:")
        for item in missing_lessons_list[:20]: # In 20 bài đầu tiên
            print(f"  ! {item}")
        if len(missing_lessons_list) > 20:
            print(f"  ... và {len(missing_lessons_list) - 20} bài khác.")

if __name__ == "__main__":
    audit_coverage()
