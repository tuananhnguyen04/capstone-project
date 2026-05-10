import os
import requests
import json
from django.core.management.base import BaseCommand
from django.conf import settings
from apps.subjects.models import Subject, SubjectDocument
from apps.curriculum.models import Chapter, Lesson, Topic, ContentChunk

def get_ai_service_url():
    # Prefer settings.AI_SERVICE_URL which handles Docker/Local context correctly
    return getattr(settings, 'AI_SERVICE_URL', 'http://ai_service:8001/api/v1/extract-toc')

class Command(BaseCommand):
    help = 'Sync textbook content with AI Service (Silent Mode for Windows)'

    def add_arguments(self, parser):
        parser.add_argument('--subject_id', type=int, help='Subject ID to sync')

    def handle(self, *args, **options):
        subject_id = options.get('subject_id')
        
        if subject_id:
            subjects = Subject.objects.filter(id=subject_id)
        else:
            subjects = Subject.objects.all()

        for subject in subjects:
            self.stdout.write(f"--- Syncing Subject ID: {subject.id} ---")
            
            doc = SubjectDocument.objects.filter(subject=subject).first()
            if not doc:
                self.stdout.write(f"   Skip: No PDF for ID {subject.id}")
                continue

            # Clear old data to ensure clean sync
            Chapter.objects.filter(subject=subject).delete()

            pdf_path = f"/app/media/{str(doc.pdf_file)}"
            self.stdout.write(f"   PDF: {pdf_path}")
            
            extract_url = get_ai_service_url()
            headers = {"X-AI-Service-Key": settings.AI_SERVICE_KEY}
            
            try:
                # 1. Extract TOC
                res = requests.post(extract_url, json={"pdf_path": pdf_path}, headers=headers, timeout=60)
                if res.status_code != 200:
                    self.stdout.write(f"   Error AI: {res.status_code}")
                    continue
                
                data = res.json()
                # Robust parsing for different AI response versions
                if isinstance(data.get('chapters'), dict):
                    toc_container = data['chapters']
                    toc = toc_container.get('chapters', [])
                    pdf_offset = toc_container.get('pdf_offset', 0)
                else:
                    toc = data.get('chapters', [])
                    pdf_offset = data.get('pdf_offset', 0)
                
                # Update subject offset
                subject.page_offset = pdf_offset
                subject.save()
                self.stdout.write(f"   Offset: {pdf_offset}")

                for ch_info in toc:
                    ch_title = ch_info.get('title', ch_info.get('chapter_title', 'Chapter'))
                    ch_order = ch_info.get('order_num', 1)
                    
                    chapter = Chapter.objects.create(
                        subject=subject,
                        title=ch_title,
                        order_num=ch_order
                    )
                    
                    lessons_data = ch_info.get('lessons', [])
                    for l_info in lessons_data:
                        l_title = l_info.get('title', l_info.get('lesson_title', 'Lesson'))
                        l_order = l_info.get('order_num', 1)
                        p_start = l_info.get('page_start', 0)
                        
                        actual_page_start = p_start + pdf_offset
                        # Simple page end estimation or use provided if any
                        actual_page_end = actual_page_start + 2

                        lesson = Lesson.objects.create(
                            chapter=chapter,
                            title=l_title,
                            order_num=l_order,
                            content=f"[PAGE {actual_page_start}-{actual_page_end}]"
                        )

                        # 2. Extract RAG Content
                        extract_pages_url = extract_url.replace("/extract-toc", "/extract-pages")
                        payload = {
                            "pdf_path": pdf_path,
                            "start_page": actual_page_start,
                            "end_page": actual_page_end
                        }
                        try:
                            r = requests.post(extract_pages_url, json=payload, headers=headers, timeout=120)
                            if r.status_code == 200:
                                rag_content = r.json().get('content', '')
                                if rag_content:
                                    topic = Topic.objects.create(
                                        lesson=lesson,
                                        title="Main Content",
                                        content=rag_content[:200] + "...",
                                        order_num=1
                                    )
                                    ContentChunk.objects.create(
                                        topic=topic,
                                        raw_content=rag_content,
                                        page_number=actual_page_start,
                                        chunk_index=1
                                    )
                        except Exception:
                            pass
                self.stdout.write(f"   SUCCESS: Saved Subject {subject.id}")
            except Exception as e:
                self.stdout.write(f"   ERROR: {str(e)}")
