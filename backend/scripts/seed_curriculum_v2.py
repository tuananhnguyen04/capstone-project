import os
import django
import random
import sys

# Thiết lập môi trường Django
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject
from apps.curriculum.models import Chapter, Lesson, Topic
from apps.quiz.models import Quiz, Question, Answer

def seed_data():
    print("Bat dau nap du lieu giao trinh quy mo lon (36 cau/chuong)...")
    
    subjects_list = [
        ("Toan hoc", "Toan"), 
        ("Vat ly", "Ly"), 
        ("Hoa hoc", "Hoa"), 
        ("Sinh hoc", "Sinh"), 
        ("Lich su", "Su"), 
        ("Dia ly", "Dia")
    ]
    grades = [10, 11, 12]
    
    for sub_full_name, sub_code in subjects_list:
        for grade in grades:
            print(f"--- Dang tao du lieu cho {sub_full_name} Lop {grade} ---")
            
            subject, _ = Subject.objects.get_or_create(
                name=f"{sub_full_name} {grade}",
                grade_level=grade,
                defaults={'description': f"Chuong trinh chuan bo giao duc mon {sub_full_name} lop {grade}"}
            )

            # Xoa cau hoi cu de nap lai dung so luong
            Question.objects.filter(quiz__subject=subject).delete()

            for c_idx in range(1, 6):
                chapter, _ = Chapter.objects.get_or_create(
                    subject=subject,
                    title=f"Chuong {c_idx}: {sub_full_name} nang cao {grade}.{c_idx}",
                    order_num=c_idx
                )
                
                for l_idx in range(1, 5):
                    lesson, _ = Lesson.objects.get_or_create(
                        chapter=chapter,
                        title=f"Bai {l_idx}: Kien thuc trong tam phan {c_idx}.{l_idx}",
                        order_num=l_idx,
                        defaults={'content': f"Noi dung bai hoc chi tiet cua bai {l_idx} chuong {c_idx}..."}
                    )
                    
                    for t_idx in range(1, 3):
                        topic, _ = Topic.objects.get_or_create(
                            lesson=lesson,
                            title=f"Muc {t_idx}: Chi tiet ky nang {c_idx}.{l_idx}.{t_idx}",
                            order_num=t_idx
                        )
                        
                        # Khởi tạo Quiz cho môn học nếu chưa có
                        Quiz.objects.get_or_create(
                            subject=subject,
                            quiz_type='PRACTICE',
                            defaults={'title': f"Kho cau hoi {sub_full_name} {grade}", 'difficulty': 'MIXED'}
                        )

    print("✅ Hoan tat khoi tao KHUNG chuong trinh! San sang cho AI nap de.")

if __name__ == "__main__":
    seed_data()
