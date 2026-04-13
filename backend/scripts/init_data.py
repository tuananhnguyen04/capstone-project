import os
import django
import sys

# Add the parent directory to sys.path so we can import django settings
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from scripts.seed_subjects import seed_subjects
from scripts.import_textbooks import import_textbooks

def main():
    print("🚀 Bắt đầu khởi tạo dữ liệu dự án...")
    
    print("\n1️⃣  Đang nạp danh sách môn học...")
    seed_subjects()
    
    print("\n2️⃣  Đang nạp sách giáo khoa (có thể mất vài phút)...")
    import_textbooks()
    
    print("\n✅ Hoàn tất khởi tạo dữ liệu!")

if __name__ == "__main__":
    main()
