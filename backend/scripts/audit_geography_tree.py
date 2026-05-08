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
from apps.curriculum.models import Chapter, Lesson

def audit_geo():
    geo_subjects = Subject.objects.filter(name__icontains='Địa lý').order_by('grade_level')
    
    print("\n" + "=".center(80, "="))
    print(" BÁO CÁO KIỂM SOÁT CẤU TRÚC MÔN ĐỊA LÝ ".center(80, " "))
    print("=".center(80, "="))
    
    for s in geo_subjects:
        print(f"\n📍 MÔN: {s.name} - LỚP {s.grade_level} (ID: {s.id})")
        chapters = Chapter.objects.filter(subject=s).order_by('order_num')
        
        if not chapters.exists():
            print("   ⚠️ TRỐNG: Chưa có dữ liệu chương.")
            continue
            
        for ch in chapters:
            print(f"   + Chương {ch.order_num}: {ch.title}")
            lessons = Lesson.objects.filter(chapter=ch).order_by('order_num')
            for ls in lessons:
                # In 30 ký tự đầu của content để check RAG tag
                tag = ls.content[:20] if ls.content else "N/A"
                print(f"      - Bài {ls.order_num}: {ls.title:<50} | {tag}")
                
    print("\n" + "=".center(80, "="))

if __name__ == "__main__":
    audit_geo()
