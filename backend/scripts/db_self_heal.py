import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.quiz.models import Question
from apps.curriculum.models import Chapter, Topic

def self_heal():
    print("🛠️ Starting Database Self-Healing...")
    
    # 1. Fix questions with topic but no chapter_title
    print("\n[Step 1] Syncing chapter_title from Topic FK...")
    qs_to_sync = Question.objects.filter(topic__isnull=False, chapter_title__in=[None, ''])
    sync_count = 0
    for q in qs_to_sync:
        try:
            q.chapter_title = q.topic.lesson.chapter.title
            q.save()
            sync_count += 1
        except Exception:
            pass
    print(f"✅ Synced {sync_count} chapter_titles.")

    # 2. Fix questions with chapter_title but no Topic FK
    print("\n[Step 2] Linking Questions to Topics via chapter_title mapping...")
    qs_to_link = Question.objects.filter(topic__isnull=True).exclude(chapter_title__in=[None, ''])
    link_count = 0
    
    # Cache chapters by subject and title to avoid excessive DB hits
    chapter_cache = {}
    
    for q in qs_to_link:
        if not q.chapter_title:
            continue
        subject = q.quiz.subject
        print(f"DEBUG: Processing Q{q.id} (Subject {subject.id}) with title '{q.chapter_title}'")
        cache_key = (subject.id, q.chapter_title.lower().strip())
        
        chapter = chapter_cache.get(cache_key)
        if not chapter:
            # Try fuzzy match
            chapter = Chapter.objects.filter(
                subject=subject, 
                title__icontains=q.chapter_title.replace("Chương", "").strip()
            ).first()
            if chapter:
                print(f"  - Found matching Chapter: {chapter.title}")
                chapter_cache[cache_key] = chapter
            else:
                print(f"  - No Chapter found for title '{q.chapter_title}'")
        
        if chapter:
            # Link to the first topic found in this chapter
            first_topic = Topic.objects.filter(lesson__chapter=chapter).first()
            if first_topic:
                q.topic = first_topic
                q.save()
                link_count += 1
                print(f"  - Linked to Topic: {first_topic.title}")
            else:
                print(f"  - No Topics found in Chapter {chapter.title}")
                
    print(f"✅ Linked {link_count} questions to actual Curriculum Topics.")

    # 3. Final Report
    remaining = Question.objects.filter(topic__isnull=True).count()
    print(f"\n--- SELF-HEAL SUMMARY ---")
    print(f"Fixed: {sync_count + link_count}")
    print(f"Remaining Orphan Questions: {remaining}")

if __name__ == "__main__":
    self_heal()
