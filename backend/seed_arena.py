import os
import django
import sys
from datetime import date

# 1. Setup Django Environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.gamification.models import DailyQuest, StoreItem

def seed_data():
    print("--- Seeding Arena & Shop Data ---")

    # 1. Seed Shop Items
    items = [
        {
            "name": "Băng nén chuỗi (Streak Freeze)",
            "slug": "streak-freeze",
            "description": "Giữ nguyên chuỗi ngày học của bạn ngay cả khi bạn nghỉ 1 ngày.",
            "price_gems": 50,
            "item_type": "STREAK_FREEZE",
            "icon_name": "fa-ice-cream"
        },
        {
            "name": "Gợi ý thông minh (Smart Hint)",
            "slug": "smart-hint",
            "description": "Nhận gợi ý từ AI cho các câu hỏi khó trong đấu trường.",
            "price_gems": 20,
            "item_type": "HINT",
            "icon_name": "fa-lightbulb"
        },
        {
            "name": "Tăng tốc XP (XP Boost)",
            "slug": "xp-boost",
            "description": "Nhận gấp đôi XP trong vòng 30 phút tiếp theo.",
            "price_gems": 100,
            "item_type": "XP_BOOST",
            "icon_name": "fa-rocket"
        }
    ]

    for item_data in items:
        item, created = StoreItem.objects.get_or_create(
            slug=item_data['slug'],
            defaults=item_data
        )
        if created:
            print(f"Created Shop Item: {item.name}")

    # 2. Seed Daily Quests (Tower Floors 1-10)
    today = date.today()
    grades = [10, 11, 12]
    
    questions_pool = [
        {
            "title": "Toán học cơ bản",
            "q": "Kết quả của phép tính 15 + 27 là bao nhiêu?",
            "opts": {"A": "32", "B": "42", "C": "52", "D": "62"},
            "ans": "B",
            "exp": "15 + 27 = 42."
        },
        {
            "title": "Vật lý lớp 12",
            "q": "Đơn vị của cường độ dòng điện là gì?",
            "opts": {"A": "Volt", "B": "Ohm", "C": "Ampere", "D": "Watt"},
            "ans": "C",
            "exp": "Ampere (A) là đơn vị đo cường độ dòng điện."
        },
        {
            "title": "Hóa học",
            "q": "Công thức hóa học của nước là gì?",
            "opts": {"A": "CO2", "B": "H2O", "C": "NaCl", "D": "O2"},
            "ans": "B",
            "exp": "Nước gồm 2 nguyên tử Hidro và 1 nguyên tử Oxy."
        },
        {
            "title": "Lịch sử",
            "q": "Chiến dịch Điện Biên Phủ kết thúc vào năm nào?",
            "opts": {"A": "1945", "B": "1954", "C": "1968", "D": "1975"},
            "ans": "B",
            "exp": "Chiến dịch Điện Biên Phủ lừng lẫy năm châu kết thúc năm 1954."
        }
    ]

    for grade in grades:
        print(f"Seeding Quests for Grade {grade}...")
        for floor in range(1, 11):
            q_data = questions_pool[(floor-1) % len(questions_pool)]
            
            quest, created = DailyQuest.objects.get_or_create(
                date=today,
                grade_level=grade,
                floor_level=floor,
                defaults={
                    "title": f"{q_data['title']} - Tầng {floor}",
                    "question_text": q_data['q'],
                    "options": q_data['opts'],
                    "correct_answer": q_data['ans'],
                    "explanation": q_data['exp']
                }
            )
            if created:
                print(f"  - Created Floor {floor}")

    print("--- Seeding Completed Successfully! ---")

if __name__ == "__main__":
    seed_data()
