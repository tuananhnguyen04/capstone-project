import os
import sys
import django

# Add the parent directory to sys.path so we can import django settings
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject, SubjectDocument

def link_docs():
    mappings = {
        59: ("GDCD 10", "books/pdfs/GDCD_10.pdf"),
        60: ("GDCD 11", "books/pdfs/GDCD_11.pdf"),
        61: ("GDCD 12", "books/pdfs/GDCD_12.pdf"),
    }
    
    for s_id, (title, path) in mappings.items():
        subject = Subject.objects.filter(id=s_id).first()
        if subject:
            doc, created = SubjectDocument.objects.get_or_create(
                subject=subject,
                defaults={'title': title, 'pdf_file': path}
            )
            if created:
                print(f"✅ Created SubjectDocument for {subject.name} Lớp {subject.grade_level}")
            else:
                print(f"ℹ️ SubjectDocument already exists for {subject.name}")

if __name__ == "__main__":
    link_docs()
