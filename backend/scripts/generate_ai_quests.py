import os
import django
import asyncio
import sys
from datetime import date

# Điều hướng đường dẫn để Django nhận diện được model
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.gamification.models import DailyQuest
from apps.subjects.models import Subject
# Import từ ai_service (cần PYTHONPATH chính xác)
sys.path.append('/app/ai_service')
from quest_generator import generate_single_quest

async def run_generation():
    print("🪄 Bắt đầu quá trình AI Soạn đề cho 3 hòn đảo...")
    today = date.today()
    grade = 12
    subjects = ["Toán học", "Vật lý", "Hóa học"]
    
    for sub_name in subjects:
        print(f"--- 🤖 AI đang suy nghĩ câu hỏi cho môn: {sub_name} ---")
        quest_data = await generate_single_quest(grade, sub_name)
        
        if quest_data:
            subj_obj = Subject.objects.filter(name=sub_name, grade_level=grade).first()
            if not subj_obj:
                subj_obj = Subject.objects.create(name=sub_name, grade_level=grade)
            
            DailyQuest.objects.update_or_create(
                date=today,
                subject=subj_obj,
                grade_level=grade,
                defaults={
                    "title": quest_data["title"],
                    "question_text": quest_data["question_text"],
                    "options": quest_data["options"],
                    "correct_answer": quest_data["correct_answer"],
                    "explanation": quest_data["explanation"]
                }
            )
            print(f"✅ Đã nạp thử thách {sub_name} vào hệ thống!")
        else:
            print(f"❌ AI gặp khó khăn khi soạn đề cho {sub_name}. Vui lòng thử lại.")

if __name__ == "__main__":
    asyncio.run(run_generation())
