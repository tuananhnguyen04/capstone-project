import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Fix Unicode for Windows
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from apps.subjects.models import Subject, SubjectDocument
from apps.curriculum.models import Chapter, Lesson

def run_mass_audit():
    subjects = Subject.objects.all().order_by('grade_level', 'name')
    
    print("\n" + "="*110)
    print(f"{'ID':<4} | {'Môn Học':<18} | {'Lớp':<5} | {'Offset':<6} | {'Chương':<7} | {'Bài':<5} | {'File PDF':<35}")
    print("-" * 110)
    
    total_books = 0
    missing_docs = 0
    for s in subjects:
        doc = SubjectDocument.objects.filter(subject=s).first()
        pdf_name = os.path.basename(doc.pdf_file.name) if doc and doc.pdf_file else "--- CHƯA CÓ PDF ---"
        
        if pdf_name == "--- CHƯA CÓ PDF ---":
            missing_docs += 1
            
        chapters_count = Chapter.objects.filter(subject=s).count()
        lessons_count = Lesson.objects.filter(chapter__subject=s).count()
        
        print(f"{s.id:<4} | {s.name:<18} | {s.grade_level:<5} | {s.page_offset:<6} | {chapters_count:<7} | {lessons_count:<5} | {pdf_name:<35}")
        total_books += 1
        
    print("-" * 110)
    print(f"THỐNG KÊ: {total_books} môn học. Trong đó {total_books - missing_docs} cuốn đã có PDF, {missing_docs} cuốn thiếu PDF.")
    print("="*110 + "\n")

if __name__ == "__main__":
    run_mass_audit()
