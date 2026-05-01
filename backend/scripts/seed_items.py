import os
import sys
import django

# Thêm thư mục gốc của backend vào PYTHONPATH
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.gamification.models import StoreItem

def seed_items():
    items = [
        {
            "name": "Băng nén chuỗi (Streak Freeze)",
            "slug": "streak-freeze",
            "description": "Bảo vệ chuỗi học tập của bạn nếu bạn quên học 1 ngày.",
            "price_gems": 50,
            "item_type": "STREAK_FREEZE",
            "icon_name": "fas fa-snowflake"
        },
        {
            "name": "Thẻ nhân đôi XP",
            "slug": "xp-booster",
            "description": "Nhận gấp đôi XP cho mọi hoạt động trong 1 giờ kế tiếp.",
            "price_gems": 100,
            "item_type": "XP_BOOST",
            "icon_name": "fas fa-bolt"
        },
        {
            "name": "Khung Avatar Ánh Kim",
            "slug": "gold-frame",
            "description": "Một khung hình lấp lánh để khẳng định đẳng cấp Học Giả của bạn.",
            "price_gems": 200,
            "item_type": "THEME",
            "icon_name": "fas fa-award"
        },
        {
            "name": "Gợi ý siêu cấp",
            "slug": "super-hint",
            "description": "Nhận gợi ý chi tiết từ AI cho các câu hỏi cực khó.",
            "price_gems": 30,
            "item_type": "HINT",
            "icon_name": "fas fa-lightbulb"
        }
    ]

    for item_data in items:
        item, created = StoreItem.objects.update_or_create(
            slug=item_data['slug'],
            defaults=item_data
        )
        if created:
            print(f"SUCCESS: Created item {item_data['slug']}")
        else:
            print(f"UPDATED: Updated item {item_data['slug']}")

if __name__ == "__main__":
    seed_items()
