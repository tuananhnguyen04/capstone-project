import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import LearningPathItem

items = LearningPathItem.objects.filter(lesson__isnull=True)
count = 0
for item in items:
    path = item.learning_path
    if path and path.chapter:
        lessons = list(path.chapter.lessons.all().order_by('order_num')) if hasattr(path.chapter, 'lessons') else list(path.chapter.lesson_set.all().order_by('order_num'))
        if lessons:
            idx = item.order_num
            if idx < len(lessons):
                item.lesson = lessons[idx]
            else:
                item.lesson = lessons[-1]
            item.item_type = 'LESSON'
            item.save()
            count += 1

print(f'Migrated {count} corrupted LearningPathItems.')
