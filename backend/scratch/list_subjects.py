import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject, SubjectDocument

def list_data():
    subjects = Subject.objects.all()
    print(f"Total Subjects: {subjects.count()}")
    for s in subjects:
        docs = s.documents.all()
        print(f"ID: {s.id} | Name: {s.name} | Grade: {s.grade_level} | Docs: {docs.count()}")
        for d in docs:
            print(f"  - Doc ID: {d.id} | Title: {d.title} | File: {d.pdf_file}")

if __name__ == "__main__":
    list_data()
