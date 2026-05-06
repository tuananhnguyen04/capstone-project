import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import LearningPathItem

items = LearningPathItem.objects.filter(item_type='TOPIC', lesson__isnull=True)
count = 0
for item in items:
    if item.topic and item.topic.lesson:
        item.lesson = item.topic.lesson
        item.item_type = 'LESSON'
        item.save()
        count += 1
print(f'Migrated {count} old LearningPathItems.')
