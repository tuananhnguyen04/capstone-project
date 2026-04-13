import os
import django
import random
from datetime import date, timedelta

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.gamification.models import DailyQuest, Badge
from apps.subjects.models import Subject
from django.contrib.auth import get_user_model

User = get_user_model()

def populate():
    print("Starting gamification data seeding...")

    # 1. Create Subjects if not exist
    subjects_data = [
        {"name": "Toán học", "grade": 12},
        {"name": "Vật lý", "grade": 12},
        {"name": "Hóa học", "grade": 12},
    ]
    
    subjects = {}
    for item in subjects_data:
        subj, created = Subject.objects.get_or_create(
            name=item["name"], 
            grade_level=item["grade"]
        )
        subjects[item["name"]] = subj
        if created:
            print(f"Created subject: {item['name']}")

    # 2. Create Daily Quests for Today (3 subjects)
    today = date.today()
    
    quests = [
        {
            "title": "Thử thách Đảo Logic",
            "subject": subjects["Toán học"],
            "question": "Cho hàm số y = f(x) có đạo hàm f'(x) = x(x-1). Số điểm cực trị của hàm số là?",
            "options": {"A": "0", "B": "1", "C": "2", "D": "3"},
            "answer": "C",
            "explanation": "Đạo hàm f'(x) đổi dấu khi đi qua x=0 và x=1. Vậy có 2 điểm cực trị."
        },
        {
            "title": "Thử thách Vịnh Năng lượng",
            "subject": subjects["Vật lý"],
            "question": "Trong dao động điều hòa, đại lượng nào sau đây biến thiên điều hòa cùng tần số với vận tốc?",
            "options": {"A": "Li độ", "B": "Gia tốc", "C": "Động năng", "D": "Cả A và B"},
            "answer": "D",
            "explanation": "Li độ, vận tốc và gia tốc đều biến thiên điều hòa với cùng một tần số f."
        },
        {
            "title": "Thử thách Đầm Phản ứng",
            "subject": subjects["Hóa học"],
            "question": "Chất nào sau đây là ancol no, đơn chức, mạch hở?",
            "options": {"A": "CH3OH", "B": "C2H4(OH)2", "C": "C6H5OH", "        D": "CH2=CH-CH2OH"},
            "answer": "A",
            "explanation": "CH3OH (Metanol) là ancol no, đơn chức, mạch hở."
        }
    ]

    for q_data in quests:
        quest, created = DailyQuest.objects.get_or_create(
            date=today,
            subject=q_data["subject"],
            grade_level=12,
            defaults={
                "title": q_data["title"],
                "question_text": q_data["question"],
                "options": q_data["options"],
                "correct_answer": q_data["answer"],
                "explanation": q_data["explanation"]
            }
        )
        if created:
            print(f"Created quest for: {q_data['subject'].name}")
        else:
            # Update existing to ensure fresh data for testing
            quest.title = q_data["title"]
            quest.question_text = q_data["question"]
            quest.options = q_data["options"]
            quest.correct_answer = q_data["answer"]
            quest.explanation = q_data["explanation"]
            quest.save()
            print(f"Updated quest for: {q_data['subject'].name}")

    # 3. Create Badges
    badges_data = [
        {"name": "Nhà Thông Thái", "desc": "Hoàn thành thử thách tất cả các đảo trong 1 ngày", "type": "SPECIAL"},
        {"name": "Kiên Trì", "desc": "Đạt chuỗi 7 ngày học tập", "type": "STREAK", "val": 7},
        {"name": "Đại Phú Hào", "desc": "Tích lũy được 500 LP", "type": "POINTS", "val": 500},
    ]

    for b_data in badges_data:
        badge, created = Badge.objects.get_or_create(
            name=b_data["name"],
            defaults={
                "description": b_data["desc"],
                "badge_type": b_data["type"],
                "requirement_value": b_data.get("val", 0)
            }
        )
        if created:
            print(f"Created badge: {b_data['name']}")

    print("Seeding completed successfully!")

if __name__ == "__main__":
    populate()
