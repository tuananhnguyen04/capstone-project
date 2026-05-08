import os
import subprocess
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

def main():
    subjects = Subject.objects.all().order_by('grade_level', 'id')
    total = subjects.count()
    
    print(f"--- Bat dau dong bo hang loat cho {total} mon hoc... ---")
    
    for i, s in enumerate(subjects):
        print(f"\n[{i+1}/{total}] Dang xu ly: {s.name} - Lop {s.grade_level} (ID: {s.id})")
        try:
            # Goi lenh manage.py sync_textbooks
            result = subprocess.run(
                ["python", "manage.py", "sync_textbooks", f"--subject_id={s.id}"],
                capture_output=True,
                text=True,
                encoding='utf-8'
            )
            
            if result.returncode == 0:
                print(f"DONE: {s.name}")
                # In ra 2 dong cuoi cua output de thay Offset
                lines = result.stdout.strip().split('\n')
                for line in lines[-3:]:
                    if "Offset" in line or "Tim thay" in line:
                        print(f"   {line}")
            else:
                print(f"ERROR: {s.name}")
                print(result.stderr)
        except Exception as e:
            print(f"SYSTEM ERROR khi xu ly {s.name}: {e}")

    print("\n" + "="*50)
    print("--- DA HOAN TAT DONG BO TOAN BO 18 CUON SACH! ---")
    print("="*50)

if __name__ == "__main__":
    main()
