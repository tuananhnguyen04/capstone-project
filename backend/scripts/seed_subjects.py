import os
import sys
import django

# Setup Django environment
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject

def seed_subjects():
    grades = [10, 11, 12]
    subjects_data = [
        {'name': 'Toán học', 'icon': 'fa-calculator'},
        {'name': 'Vật lý', 'icon': 'fa-atom'},
        {'name': 'Hóa học', 'icon': 'fa-flask'},
        {'name': 'Địa lý', 'icon': 'fa-globe-asia'},
        {'name': 'Lịch sử', 'icon': 'fa-landmark'},
        {'name': 'Giáo dục công dân', 'icon': 'fa-balance-scale'},
    ]

    print("--- Bắt đầu khởi tạo dữ liệu môn học ---")
    
    # Xóa dữ liệu cũ để tránh trùng lặp nếu cần (Cẩn thận: Điều này sẽ xóa cả các tài liệu liên quan)
    # Subject.objects.all().delete() 

    count = 0
    for grade in grades:
        for sub in subjects_data:
            subject, created = Subject.objects.get_or_create(
                name=sub['name'],
                grade_level=grade,
                defaults={
                    'icon_url': sub['icon'],
                    'description': f'Chương trình {sub["name"]} lớp {grade}'
                }
            )
            if created:
                print(f"✅ Đã tạo: {sub['name']} - Lớp {grade}")
                count += 1
            else:
                print(f"ℹ️ Đã tồn tại: {sub['name']} - Lớp {grade}")

    print(f"--- Hoàn tất! Đã thêm mới {count} môn học. ---")

if __name__ == '__main__':
    seed_subjects()
